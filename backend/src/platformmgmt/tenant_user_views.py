"""
Vues pour la gestion des utilisateurs de tenant.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from core.tenant_context import assigned_tenant_ids, is_platform_operator, user_can_access_tenant
from core.openapi import swagger_fake_queryset
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiParameter, extend_schema
from django.shortcuts import get_object_or_404
from django.db import transaction

from .models import TenantUser
from .serializers import TenantUserSerializer, CreateTenantUserSerializer
from sitesmgmt.models import Tenant
from accounts.models import User
from .simple_user_views import send_welcome_email
from drf_spectacular.utils import extend_schema
from core.openapi import ApiEnvelopeSerializer, EmptySerializer


class TenantUserViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des utilisateurs de tenant.
    """
    serializer_class = TenantUserSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy', 'add_user_to_tenant'):
            from platformmgmt.permissions import IsPlatformAdmin
            return [IsAuthenticated(), IsPlatformAdmin()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Récupérer les utilisateurs de tenant selon le contexte."""
        qs = TenantUser.objects.filter(is_active=True).select_related('user', 'tenant', 'assigned_by')
        fake = swagger_fake_queryset(self, qs)
        if fake is not None:
            return fake
        tenant_id = self.request.query_params.get('tenant_id')
        if not is_platform_operator(self.request.user):
            qs = qs.filter(tenant_id__in=assigned_tenant_ids(self.request.user))
        if tenant_id:
            tenant = Tenant.objects.filter(id=tenant_id).first()
            if tenant is None or not user_can_access_tenant(self.request.user, tenant):
                return qs.none()
            qs = qs.filter(tenant_id=tenant_id)
        return qs
    
    def perform_create(self, serializer):
        """Créer un utilisateur de tenant."""
        serializer.save(assigned_by=self.request.user)
    
    @action(detail=False, methods=['post'], url_path='add-user-to-tenant')
    def add_user_to_tenant(self, request):
        """
        Ajouter un utilisateur à un tenant avec un rôle spécifique.
        
        POST /api/v1/platform/tenant-users/add-user-to-tenant/
        {
            "user_id": 123,
            "tenant_id": 456,
            "role": "TENANT_ADMIN",
            "expires_at": "2025-12-31T23:59:59Z",  # optionnel
            "notes": "Notes additionnelles"  # optionnel
        }
        """
        serializer = CreateTenantUserSerializer(data=request.data)
        if serializer.is_valid():
            try:
                with transaction.atomic():
                    # Créer le TenantUser
                    # Pour les tests sans authentification, utiliser l'utilisateur créé comme assigned_by
                    assigned_by_user = request.user if request.user.is_authenticated else User.objects.get(id=serializer.validated_data['user_id'])
                    
                    tenant_user = TenantUser.objects.create(
                        user_id=serializer.validated_data['user_id'],
                        tenant_id=serializer.validated_data['tenant_id'],
                        role=serializer.validated_data['role'],
                        expires_at=serializer.validated_data.get('expires_at'),
                        notes=serializer.validated_data.get('notes', ''),
                        assigned_by=assigned_by_user,
                        is_active=True
                    )
                    
                    # Log pour vérifier la création
                    print(f"✅ TenantUser créé: ID={tenant_user.id}, User={tenant_user.user_id}, Tenant={tenant_user.tenant_id}, Role={tenant_user.role}")
                    
                    # Créer les UserSiteAssignment pour tous les sites du tenant
                    from sitesmgmt.models import UserSiteAssignment
                    from accounts.models import Role
                    from sitesmgmt.models import Site
                    
                    # Récupérer tous les sites actifs du tenant
                    tenant_sites = Site.objects.filter(
                        tenant_id=serializer.validated_data['tenant_id'],
                        is_active=True
                    )
                    
                    print(f"🏢 Sites trouvés pour le tenant: {tenant_sites.count()}")
                    
                    # Mapper les rôles TenantUser vers les rôles Role
                    role_mapping = {
                        'TENANT_OWNER': 'TENANT_OWNER',
                        'TENANT_ADMIN': 'TENANT_ADMIN', 
                        'TENANT_MANAGER': 'TENANT_MANAGER'
                    }
                    
                    target_role_name = role_mapping.get(serializer.validated_data['role'])
                    if not target_role_name:
                        print(f"⚠️ Rôle {serializer.validated_data['role']} non mappé")
                        target_role_name = 'TENANT_MANAGER'  # Rôle par défaut
                    
                    # Chercher le rôle dans la table Role
                    try:
                        role_obj = Role.objects.get(name=target_role_name)
                        print(f"🎭 Rôle trouvé: {role_obj.name}")
                    except Role.DoesNotExist:
                        print(f"❌ Rôle {target_role_name} non trouvé dans la table Role")
                        # Créer le rôle s'il n'existe pas
                        role_obj = Role.objects.create(
                            name=target_role_name,
                            display_name=target_role_name.replace('_', ' ').title(),
                            description=f"Rôle {target_role_name} pour les utilisateurs de tenant"
                        )
                        print(f"✅ Rôle créé: {role_obj.name}")
                    
                    # Créer les UserSiteAssignment pour chaque site
                    created_assignments = []
                    for site in tenant_sites:
                        # Vérifier si l'assignation existe déjà
                        existing_assignment = UserSiteAssignment.objects.filter(
                            user_id=serializer.validated_data['user_id'],
                            site=site,
                            role=role_obj
                        ).first()
                        
                        if existing_assignment:
                            print(f"⚠️ Assignation existante pour {site.name}, mise à jour...")
                            existing_assignment.is_active = True
                            existing_assignment.session_type = 'PERMANENTE'
                            existing_assignment.save()
                            created_assignments.append(existing_assignment)
                        else:
                            # Créer une nouvelle assignation
                            assignment = UserSiteAssignment.objects.create(
                                user_id=serializer.validated_data['user_id'],
                                site=site,
                                role=role_obj,
                                session_type='PERMANENTE',
                                is_active=True,
                                is_default=False,  # Le premier site sera défini comme défaut
                                created_by=assigned_by_user
                            )
                            created_assignments.append(assignment)
                            print(f"✅ UserSiteAssignment créé: {assignment.user.username} - {assignment.site.name} ({assignment.role.name})")
                    
                    # Définir le premier site comme site par défaut
                    if created_assignments:
                        first_assignment = created_assignments[0]
                        first_assignment.is_default = True
                        first_assignment.save()
                        print(f"🏠 Site par défaut défini: {first_assignment.site.name}")
                    
                    print(f"📊 Total d'assignations créées/mises à jour: {len(created_assignments)}")
                    
                    # Vérifier que l'objet a bien été créé
                    created_count = TenantUser.objects.filter(
                        user_id=serializer.validated_data['user_id'],
                        tenant_id=serializer.validated_data['tenant_id']
                    ).count()
                    print(f"📊 Nombre de TenantUser pour cet utilisateur/tenant: {created_count}")
                    
                    # Note: L'email de bienvenue est déjà envoyé lors de la création de l'utilisateur
                    # dans smart_user_handler, donc pas besoin de l'envoyer ici pour éviter les doublons
                    print(f"📧 Email de bienvenue déjà envoyé lors de la création de l'utilisateur")
                    
                    # Retourner les données sérialisées
                    response_serializer = TenantUserSerializer(tenant_user)
                    return Response(response_serializer.data, status=status.HTTP_201_CREATED)
                    
            except Exception as e:
                return Response(
                    {'error': f'Erreur lors de la création: {str(e)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate_user(self, request, pk=None):
        """
        Désactiver un utilisateur de tenant.
        
        POST /api/v1/platform/tenant-users/{id}/deactivate/
        """
        tenant_user = self.get_object()
        tenant_user.is_active = False
        tenant_user.save()
        
        serializer = self.get_serializer(tenant_user)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'], url_path='activate')
    def activate_user(self, request, pk=None):
        """
        Réactiver un utilisateur de tenant.
        
        POST /api/v1/platform/tenant-users/{id}/activate/
        """
        tenant_user = self.get_object()
        tenant_user.is_active = True
        tenant_user.save()
        
        serializer = self.get_serializer(tenant_user)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'], url_path='available-users')
    def get_available_users(self, request):
        """
        Récupérer la liste des utilisateurs disponibles pour être assignés à un tenant.
        
        GET /api/v1/platform/tenant-users/available-users/?tenant_id=123
        """
        tenant_id = request.query_params.get('tenant_id')
        if not tenant_id:
            return Response(
                {'error': 'tenant_id est requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Récupérer les utilisateurs qui ne sont pas déjà assignés à ce tenant
        assigned_user_ids = TenantUser.objects.filter(
            tenant_id=tenant_id,
            is_active=True
        ).values_list('user_id', flat=True)
        
        available_users = User.objects.filter(
            is_active=True
        ).exclude(id__in=assigned_user_ids).values(
            'id', 'username', 'email', 'first_name', 'last_name'
        )
        
        return Response({
            'available_users': list(available_users),
            'tenant_id': tenant_id
        })
    
    @action(detail=False, methods=['post'], url_path='sync-roles')
    def sync_tenant_users_to_roles(self, request):
        """
        Synchroniser tous les TenantUser avec la table UserSiteAssignment.
        
        POST /api/v1/platform/tenant-users/sync-roles/
        """
        from sitesmgmt.models import UserSiteAssignment
        from accounts.models import Role
        from sitesmgmt.models import Site
        
        try:
            with transaction.atomic():
                # Récupérer tous les TenantUser actifs
                tenant_users = TenantUser.objects.filter(is_active=True).select_related('user', 'tenant')
                
                print(f"🔄 Synchronisation de {tenant_users.count()} TenantUser...")
                
                sync_results = {
                    'processed': 0,
                    'created': 0,
                    'updated': 0,
                    'errors': []
                }
                
                for tenant_user in tenant_users:
                    try:
                        sync_results['processed'] += 1
                        
                        # Récupérer tous les sites du tenant
                        tenant_sites = Site.objects.filter(
                            tenant=tenant_user.tenant,
                            is_active=True
                        )
                        
                        # Mapper le rôle
                        role_mapping = {
                            'TENANT_OWNER': 'TENANT_OWNER',
                            'TENANT_ADMIN': 'TENANT_ADMIN', 
                            'TENANT_MANAGER': 'TENANT_MANAGER'
                        }
                        
                        target_role_name = role_mapping.get(tenant_user.role, 'TENANT_MANAGER')
                        
                        # Chercher ou créer le rôle
                        role_obj, created = Role.objects.get_or_create(
                            name=target_role_name,
                            defaults={
                                'display_name': target_role_name.replace('_', ' ').title(),
                                'description': f"Rôle {target_role_name} pour les utilisateurs de tenant"
                            }
                        )
                        
                        if created:
                            print(f"✅ Rôle créé: {role_obj.name}")
                        
                        # Créer les UserSiteAssignment pour chaque site
                        for site in tenant_sites:
                            assignment, created = UserSiteAssignment.objects.get_or_create(
                                user=tenant_user.user,
                                site=site,
                                role=role_obj,
                                defaults={
                                    'session_type': 'PERMANENTE',
                                    'is_active': True,
                                    'is_default': False,
                                    'created_by': tenant_user.assigned_by
                                }
                            )
                            
                            if created:
                                sync_results['created'] += 1
                                print(f"✅ UserSiteAssignment créé: {assignment.user.username} - {assignment.site.name}")
                            else:
                                # Mettre à jour l'assignation existante
                                assignment.is_active = True
                                assignment.session_type = 'PERMANENTE'
                                assignment.save()
                                sync_results['updated'] += 1
                                print(f"🔄 UserSiteAssignment mis à jour: {assignment.user.username} - {assignment.site.name}")
                        
                        # Définir le premier site comme défaut pour cet utilisateur
                        first_assignment = UserSiteAssignment.objects.filter(
                            user=tenant_user.user,
                            is_active=True
                        ).first()
                        
                        if first_assignment and not first_assignment.is_default:
                            # Désactiver tous les autres sites par défaut
                            UserSiteAssignment.objects.filter(
                                user=tenant_user.user,
                                is_default=True
                            ).update(is_default=False)
                            
                            # Activer le premier site comme défaut
                            first_assignment.is_default = True
                            first_assignment.save()
                            print(f"🏠 Site par défaut défini: {first_assignment.site.name}")
                            
                    except Exception as e:
                        error_msg = f"Erreur pour TenantUser {tenant_user.id}: {str(e)}"
                        sync_results['errors'].append(error_msg)
                        print(f"❌ {error_msg}")
                
                return Response({
                    'message': 'Synchronisation terminée',
                    'results': sync_results
                }, status=status.HTTP_200_OK)
                
        except Exception as e:
            return Response(
                {'error': f'Erreur lors de la synchronisation: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@extend_schema(request=EmptySerializer, responses={200: ApiEnvelopeSerializer})
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def sync_tenant_users_to_roles_public(request):
    if not is_platform_operator(request.user):
        return Response({'error': 'Accès plateforme requis'}, status=status.HTTP_403_FORBIDDEN)
    """
    Endpoint public pour synchroniser tous les TenantUser avec la table UserSiteAssignment.
    
    POST /api/v1/platform/sync-roles/
    """
    from sitesmgmt.models import UserSiteAssignment
    from accounts.models import Role
    from sitesmgmt.models import Site
    
    try:
        with transaction.atomic():
            # Récupérer tous les TenantUser actifs
            tenant_users = TenantUser.objects.filter(is_active=True).select_related('user', 'tenant')
            
            print(f"🔄 Synchronisation de {tenant_users.count()} TenantUser...")
            
            sync_results = {
                'processed': 0,
                'created': 0,
                'updated': 0,
                'errors': []
            }
            
            for tenant_user in tenant_users:
                try:
                    sync_results['processed'] += 1
                    
                    # Récupérer tous les sites du tenant
                    tenant_sites = Site.objects.filter(
                        tenant=tenant_user.tenant,
                        is_active=True
                    )
                    
                    # Mapper le rôle
                    role_mapping = {
                        'TENANT_OWNER': 'TENANT_OWNER',
                        'TENANT_ADMIN': 'TENANT_ADMIN', 
                        'TENANT_MANAGER': 'TENANT_MANAGER'
                    }
                    
                    target_role_name = role_mapping.get(tenant_user.role, 'TENANT_MANAGER')
                    
                    # Chercher ou créer le rôle
                    role_obj, created = Role.objects.get_or_create(
                        name=target_role_name,
                        defaults={
                            'display_name': target_role_name.replace('_', ' ').title(),
                            'description': f"Rôle {target_role_name} pour les utilisateurs de tenant"
                        }
                    )
                    
                    if created:
                        print(f"✅ Rôle créé: {role_obj.name}")
                    
                    # Créer les UserSiteAssignment pour chaque site
                    for site in tenant_sites:
                        assignment, created = UserSiteAssignment.objects.get_or_create(
                            user=tenant_user.user,
                            site=site,
                            role=role_obj,
                            defaults={
                                'session_type': 'PERMANENTE',
                                'is_active': True,
                                'is_default': False,
                                'created_by': tenant_user.assigned_by
                            }
                        )
                        
                        if created:
                            sync_results['created'] += 1
                            print(f"✅ UserSiteAssignment créé: {assignment.user.username} - {assignment.site.name}")
                        else:
                            # Mettre à jour l'assignation existante
                            assignment.is_active = True
                            assignment.session_type = 'PERMANENTE'
                            assignment.save()
                            sync_results['updated'] += 1
                            print(f"🔄 UserSiteAssignment mis à jour: {assignment.user.username} - {assignment.site.name}")
                    
                    # Définir le premier site comme défaut pour cet utilisateur
                    first_assignment = UserSiteAssignment.objects.filter(
                        user=tenant_user.user,
                        is_active=True
                    ).first()
                    
                    if first_assignment and not first_assignment.is_default:
                        # Désactiver tous les autres sites par défaut
                        UserSiteAssignment.objects.filter(
                            user=tenant_user.user,
                            is_default=True
                        ).update(is_default=False)
                        
                        # Activer le premier site comme défaut
                        first_assignment.is_default = True
                        first_assignment.save()
                        print(f"🏠 Site par défaut défini: {first_assignment.site.name}")
                        
                except Exception as e:
                    error_msg = f"Erreur pour TenantUser {tenant_user.id}: {str(e)}"
                    sync_results['errors'].append(error_msg)
                    print(f"❌ {error_msg}")
            
            return Response({
                'message': 'Synchronisation terminée',
                'results': sync_results
            }, status=status.HTTP_200_OK)
            
    except Exception as e:
        return Response(
            {'error': f'Erreur lors de la synchronisation: {str(e)}'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    @extend_schema(
        parameters=[
            OpenApiParameter('tenant_id', OpenApiTypes.INT, OpenApiParameter.PATH),
        ],
        responses={200: TenantUserSerializer(many=True)},
    )
    @action(detail=False, methods=['get'], url_path='(?P<tenant_id>[^/.]+)')
    def get_tenant_users(self, request, tenant_id=None):
        """
        Récupérer tous les utilisateurs d'un tenant spécifique.
        
        GET /api/v1/platform/tenant-users/{tenant_id}/
        """
        tenant = get_object_or_404(Tenant, id=tenant_id)
        
        tenant_users = TenantUser.objects.filter(
            tenant=tenant,
            is_active=True
        ).select_related('user', 'assigned_by').order_by('-assigned_at')
        
        # Log pour diagnostic
        print(f"🔍 Recherche des utilisateurs pour le tenant {tenant_id} ({tenant.name})")
        print(f"📊 Nombre de TenantUser trouvés: {tenant_users.count()}")
        
        for tu in tenant_users:
            print(f"  - TenantUser ID: {tu.id}, User: {tu.user.username}, Role: {tu.role}, Actif: {tu.is_active}")
        
        serializer = self.get_serializer(tenant_users, many=True)
        
        return Response(serializer.data)

    @action(detail=True, methods=['delete'], url_path='remove-from-tenant')
    def remove_user_from_tenant(self, request, pk=None):
        """
        Supprimer/détacher un utilisateur d'un tenant.
        L'utilisateur reste dans la base de données mais n'est plus associé au tenant.
        
        DELETE /api/v1/platform/tenant-users/{id}/remove-from-tenant/
        """
        try:
            tenant_user = self.get_object()
            
            # Vérifier que ce n'est pas le propriétaire du tenant
            if tenant_user.role == 'TENANT_OWNER':
                return Response(
                    {'error': 'Impossible de supprimer le propriétaire du tenant'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Supprimer les UserSiteAssignment associés
            from sitesmgmt.models import UserSiteAssignment
            from sitesmgmt.models import Site
            
            # Récupérer tous les sites du tenant
            tenant_sites = Site.objects.filter(
                tenant=tenant_user.tenant,
                is_active=True
            )
            
            # Supprimer les assignations pour tous les sites du tenant
            assignments_deleted = UserSiteAssignment.objects.filter(
                user=tenant_user.user,
                site__in=tenant_sites
            ).delete()
            
            print(f"🗑️ TenantUser supprimé: ID={tenant_user.id}, User={tenant_user.user.username}")
            print(f"🗑️ UserSiteAssignments supprimés: {assignments_deleted[0]}")
            
            # Supprimer le TenantUser
            tenant_user.delete()
            
            return Response(
                {
                    'message': f'Utilisateur "{tenant_user.user.username}" détaché du tenant avec succès',
                    'deleted_assignments': assignments_deleted[0]
                },
                status=status.HTTP_200_OK
            )
            
        except Exception as e:
            print(f"❌ Erreur lors de la suppression: {str(e)}")
            return Response(
                {'error': f'Erreur lors de la suppression: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

