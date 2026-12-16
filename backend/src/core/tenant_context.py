"""
Résolution et validation du contexte multi-tenant.

Le middleware Django s'exécute avant l'authentification JWT de DRF.
Ce module authentifie le JWT si besoin, puis n'attache un tenant/site
que si l'utilisateur y est affecté (ou est administrateur plateforme).
"""
from __future__ import annotations

import logging
from typing import Optional, Tuple

from django.db.models import Q, QuerySet

logger = logging.getLogger(__name__)


def is_platform_operator(user) -> bool:
    if not user or not getattr(user, 'is_authenticated', False):
        return False
    return bool(getattr(user, 'is_superuser', False) or getattr(user, 'is_staff', False))


def ensure_request_user(request):
    """
    Retourne l'utilisateur authentifié.
    Django AuthenticationMiddleware ne voit que la session ; le JWT est
    résolu ici pour que le contexte tenant soit disponible tôt.
    """
    user = getattr(request, 'user', None)
    if user is not None and getattr(user, 'is_authenticated', False):
        return user

    try:
        from rest_framework_simplejwt.authentication import JWTAuthentication

        authenticated = JWTAuthentication().authenticate(request)
        if authenticated:
            user, token = authenticated
            request.user = user
            request.auth = token
            return user
    except Exception:
        logger.debug('JWT non résolu pour le contexte tenant', exc_info=True)

    return user


def assigned_site_ids(user) -> list:
    if not user or not getattr(user, 'is_authenticated', False):
        return []
    from sitesmgmt.models import UserSiteAssignment

    return list(
        UserSiteAssignment.objects.filter(user=user, is_active=True, site__is_active=True)
        .values_list('site_id', flat=True)
    )


def assigned_tenant_ids(user) -> list:
    if not user or not getattr(user, 'is_authenticated', False):
        return []
    from sitesmgmt.models import UserSiteAssignment

    return list(
        UserSiteAssignment.objects.filter(user=user, is_active=True, site__is_active=True)
        .values_list('site__tenant_id', flat=True)
        .distinct()
    )


def user_can_access_site(user, site) -> bool:
    if not user or not getattr(user, 'is_authenticated', False) or site is None:
        return False
    if is_platform_operator(user):
        return True
    from sitesmgmt.models import UserSiteAssignment

    return UserSiteAssignment.objects.filter(
        user=user, site=site, is_active=True
    ).exists()


def user_can_access_tenant(user, tenant) -> bool:
    if not user or not getattr(user, 'is_authenticated', False) or tenant is None:
        return False
    if is_platform_operator(user):
        return True
    from sitesmgmt.models import UserSiteAssignment

    return UserSiteAssignment.objects.filter(
        user=user, is_active=True, site__tenant=tenant
    ).exists()


def _default_assignment(user):
    from sitesmgmt.models import UserSiteAssignment

    return (
        UserSiteAssignment.objects.filter(
            user=user, is_active=True, site__is_active=True
        )
        .select_related('site', 'site__tenant')
        .order_by('-is_default', 'id')
        .first()
    )


def attach_tenant_context(request):
    """Copie le contexte validé sur la requête DRF après authentification."""
    django_request = getattr(request, '_request', request)
    if getattr(django_request, 'user', None) is None or not getattr(django_request.user, 'is_authenticated', False):
        django_request.user = getattr(request, 'user', django_request.user)
    if (
        getattr(django_request, 'active_site', None) is None
        and getattr(django_request, 'active_tenant', None) is None
        and not getattr(django_request, 'tenant_context_denied', False)
    ):
        resolve_and_attach_tenant_context(django_request)
    request.active_tenant = getattr(django_request, 'active_tenant', None)
    request.active_site = getattr(django_request, 'active_site', None)
    request.active_tenant_id = getattr(django_request, 'active_tenant_id', None)
    request.active_site_id = getattr(django_request, 'active_site_id', None)
    request.tenant_context_denied = getattr(django_request, 'tenant_context_denied', False)
    return request.active_tenant, request.active_site


def resolve_and_attach_tenant_context(request) -> Tuple[Optional[object], Optional[object]]:
    """
    Valide les identifiants tenant/site et les attache à la requête.
    Un header non autorisé n'est jamais accepté ; le contexte reste vide
    plutôt que de basculer silencieusement vers un autre tenant.
    """
    request.active_tenant_id = None
    request.active_site_id = None
    request.active_tenant = None
    request.active_site = None
    request.tenant_context_denied = False

    user = ensure_request_user(request)
    if not user or not getattr(user, 'is_authenticated', False):
        return None, None

    from sitesmgmt.models import Site, Tenant

    tenant_id = request.META.get('HTTP_X_TENANT_ID') or request.GET.get('tenant_id')
    site_id = request.META.get('HTTP_X_SITE_ID') or request.GET.get('site_id')
    site_code = request.META.get('HTTP_X_ACTIVE_SITE') or request.headers.get('X-Active-Site')

    site = None
    tenant = None

    try:
        if site_id:
            site = Site.objects.select_related('tenant').filter(id=site_id, is_active=True).first()
        elif site_code:
            site = Site.objects.select_related('tenant').filter(code=site_code, is_active=True).first()

        if tenant_id:
            tenant = Tenant.objects.filter(id=tenant_id).first()

        if site is not None:
            if tenant is not None and site.tenant_id != tenant.id:
                logger.warning(
                    'Contexte tenant/site incohérent user=%s tenant=%s site=%s',
                    getattr(user, 'id', None), tenant_id, getattr(site, 'id', None),
                )
                request.tenant_context_denied = True
                return None, None
            tenant = site.tenant

        requested = bool(site_id or site_code or tenant_id)
        if requested:
            if site is not None and not user_can_access_site(user, site):
                logger.warning(
                    'Accès site refusé user=%s site=%s',
                    getattr(user, 'id', None), getattr(site, 'id', None),
                )
                request.tenant_context_denied = True
                return None, None
            if tenant is not None and not user_can_access_tenant(user, tenant):
                logger.warning(
                    'Accès tenant refusé user=%s tenant=%s',
                    getattr(user, 'id', None), getattr(tenant, 'id', None),
                )
                request.tenant_context_denied = True
                return None, None
            if site is None and tenant is None:
                request.tenant_context_denied = True
                return None, None
        else:
            assignment = _default_assignment(user)
            if assignment:
                site = assignment.site
                tenant = assignment.site.tenant
            elif is_platform_operator(user):
                return None, None
            else:
                return None, None

        if tenant is not None:
            request.active_tenant = tenant
            request.active_tenant_id = tenant.id
        if site is not None:
            request.active_site = site
            request.active_site_id = site.id
        return tenant, site
    except Exception:
        logger.exception('Erreur de résolution du contexte tenant')
        request.tenant_context_denied = True
        return None, None


def scope_queryset(queryset: QuerySet, request, *, tenant_field='tenant', site_field='site') -> QuerySet:
    """
    Filtre un queryset métier selon le contexte validé.
    Fail-closed : sans contexte ni affectation, aucun enregistrement.
    Les opérateurs plateforme sans header voient l'ensemble (console plateforme).
    """
    user = getattr(request, 'user', None)
    model = queryset.model

    def _has_lookup(field):
        if not field:
            return False
        root = field.split('__')[0]
        return hasattr(model, root)

    has_tenant = _has_lookup(tenant_field)
    has_site = _has_lookup(site_field)
    if not has_tenant and not has_site:
        return queryset

    if getattr(request, 'tenant_context_denied', False):
        return queryset.none()

    active_tenant = getattr(request, 'active_tenant', None)
    active_site = getattr(request, 'active_site', None)

    if active_tenant is None and active_site is None:
        resolve_and_attach_tenant_context(request)
        active_tenant = getattr(request, 'active_tenant', None)
        active_site = getattr(request, 'active_site', None)

    if getattr(request, 'tenant_context_denied', False):
        return queryset.none()

    if is_platform_operator(user) and active_tenant is None and active_site is None:
        return queryset

    if active_site is not None:
        filters = Q()
        if has_site:
            site_q = Q(**{site_field: active_site})
            if '__' not in (site_field or ''):
                if has_tenant:
                    site_q = site_q | (
                        Q(**{f'{site_field}__isnull': True})
                        & Q(**{tenant_field: active_site.tenant})
                    )
                    # Catalogues / pesées historiques non tamponnés restent visibles
                    # pour les utilisateurs affectés (compatibilité métier).
                    site_q = site_q | (
                        Q(**{f'{site_field}__isnull': True})
                        & Q(**{f'{tenant_field}__isnull': True})
                    )
                else:
                    site_q = site_q | Q(**{f'{site_field}__isnull': True})
            filters &= site_q
        elif has_tenant:
            filters &= Q(**{tenant_field: active_site.tenant}) | Q(**{f'{tenant_field}__isnull': True})
        return queryset.filter(filters)

    if active_tenant is not None and has_tenant:
        return queryset.filter(
            Q(**{tenant_field: active_tenant}) | Q(**{f'{tenant_field}__isnull': True})
        )

    if user and getattr(user, 'is_authenticated', False) and not is_platform_operator(user):
        site_ids = assigned_site_ids(user)
        tenant_ids = assigned_tenant_ids(user)
        if not site_ids and not tenant_ids:
            return queryset.none()
        filters = Q()
        if has_site and site_ids:
            filters |= Q(**{f'{site_field}_id__in': site_ids})
        if has_tenant and tenant_ids:
            filters |= Q(**{f'{tenant_field}_id__in': tenant_ids})
            if has_site:
                filters |= Q(**{f'{site_field}__isnull': True, f'{tenant_field}_id__in': tenant_ids})
        return queryset.filter(filters) if filters else queryset.none()

    return queryset.none()


def scope_mouvement_queryset(queryset: QuerySet, request) -> QuerySet:
    """Filtre les mouvements de stock via magasins et/ou pesées du contexte."""
    from weighing.models import Pesee

    scoped_pesees = scope_queryset(Pesee.objects.all(), request)
    user = getattr(request, 'user', None)
    if getattr(request, 'tenant_context_denied', False):
        return queryset.none()

    active_site = getattr(request, 'active_site', None)
    active_tenant = getattr(request, 'active_tenant', None)
    if active_tenant is None and active_site is None:
        resolve_and_attach_tenant_context(request)
        active_site = getattr(request, 'active_site', None)
        active_tenant = getattr(request, 'active_tenant', None)
        scoped_pesees = scope_queryset(Pesee.objects.all(), request)

    if is_platform_operator(user) and active_tenant is None and active_site is None:
        return queryset

    site_ids = []
    if active_site is not None:
        site_ids = [active_site.id]
    elif active_tenant is not None:
        from sitesmgmt.models import Site

        site_ids = list(
            Site.objects.filter(tenant=active_tenant, is_active=True).values_list('id', flat=True)
        )
        if not is_platform_operator(user):
            allowed = set(assigned_site_ids(user))
            site_ids = [sid for sid in site_ids if sid in allowed]
    elif user and getattr(user, 'is_authenticated', False) and not is_platform_operator(user):
        site_ids = assigned_site_ids(user)
    else:
        return queryset.none()

    if not site_ids and not scoped_pesees.exists():
        return queryset.none()

    return queryset.filter(
        Q(magasin_source__site_id__in=site_ids)
        | Q(magasin_destination__site_id__in=site_ids)
        | Q(pesee__in=scoped_pesees)
        | Q(
            magasin_source__isnull=True,
            magasin_destination__isnull=True,
            pesee__isnull=True,
        )
    ).distinct()


def scope_workflow_queryset(queryset: QuerySet, request) -> QuerySet:
    """
    WeighingWorkflow stocke tenant_id/site_id en UUID alors que Site/Tenant
    utilisent des entiers. On compare en chaîne et on conserve les lignes
    historiques sans identifiant (compatibilité agents / parcours existants).
    """
    user = getattr(request, 'user', None)
    if getattr(request, 'tenant_context_denied', False):
        return queryset.none()
    if getattr(request, 'active_tenant', None) is None and getattr(request, 'active_site', None) is None:
        resolve_and_attach_tenant_context(request)
    if getattr(request, 'tenant_context_denied', False):
        return queryset.none()

    active_site = getattr(request, 'active_site', None)
    active_tenant = getattr(request, 'active_tenant', None)
    if is_platform_operator(user) and active_tenant is None and active_site is None:
        return queryset

    unlabeled = Q(site_id__isnull=True, tenant_id__isnull=True)
    if active_site is not None:
        return queryset.filter(
            Q(site_id=str(active_site.id))
            | Q(site_id__isnull=True, tenant_id=str(active_site.tenant_id))
            | unlabeled
        )
    if active_tenant is not None:
        return queryset.filter(Q(tenant_id=str(active_tenant.id)) | unlabeled)
    if user and getattr(user, 'is_authenticated', False) and not is_platform_operator(user):
        tenant_ids = [str(tid) for tid in assigned_tenant_ids(user)]
        site_ids = [str(sid) for sid in assigned_site_ids(user)]
        if not tenant_ids and not site_ids:
            return queryset.none()
        return queryset.filter(Q(tenant_id__in=tenant_ids) | Q(site_id__in=site_ids) | unlabeled)
    return queryset.none()
