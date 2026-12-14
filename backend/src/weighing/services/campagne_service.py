"""
Services métier pour le cycle de vie des campagnes agricoles.
"""
from __future__ import annotations

from django.db import transaction
from django.db.models import Count, Sum, Q
from django.utils import timezone

from weighing.models import (
    Campagne,
    CampagneEvenement,
    StatutCampagne,
    TypeEvenementCampagne,
    Pesee,
    StatutPesee,
)


class CampagneError(Exception):
    """Erreur métier campagne."""


def _log_event(campagne, type_evenement, message, user=None, metadata=None):
    return CampagneEvenement.objects.create(
        campagne=campagne,
        type_evenement=type_evenement,
        message=message,
        auteur=user if getattr(user, 'is_authenticated', False) else None,
        metadata=metadata or {},
    )


def _campagnes_couvrant_site(qs, site):
    """Filtre les campagnes dont le périmètre inclut ce site."""
    if site is None:
        return qs.filter(tous_les_sites=True)
    return qs.filter(
        Q(tous_les_sites=True) | Q(sites=site)
    ).distinct()


def _perimetres_se_chevauchent(a: Campagne, b: Campagne) -> bool:
    """True si deux campagnes couvrent au moins un site en commun."""
    if a.tous_les_sites or b.tous_les_sites:
        # Même tenant déjà garanti par l'appelant
        return True
    ids_a = set(a.sites.values_list('id', flat=True))
    ids_b = set(b.sites.values_list('id', flat=True))
    return bool(ids_a & ids_b)


def get_campagne_active(tenant, site=None):
    """
    Campagne courante pour le tenant (ouverte de préférence, sinon suspendue).
    Si site fourni : préfère une campagne ciblant ce site, sinon « tous les sites ».
    """
    if not tenant and site is not None:
        tenant = getattr(site, 'tenant', None)

    if not tenant:
        # Dernier recours : campagne ouverte sans tenant (données legacy) couvrant le site
        qs = Campagne.objects.filter(
            tenant__isnull=True,
            statut__in=[StatutCampagne.OUVERTE, StatutCampagne.SUSPENDUE],
        ).prefetch_related('sites')
        if site is not None:
            qs = _campagnes_couvrant_site(qs, site)
        return qs.filter(statut=StatutCampagne.OUVERTE).order_by(
            '-date_ouverture_reelle', '-id'
        ).first() or qs.filter(statut=StatutCampagne.SUSPENDUE).order_by(
            '-date_ouverture_reelle', '-id'
        ).first()

    qs = Campagne.objects.filter(
        Q(tenant=tenant) | Q(tenant__isnull=True),
        statut__in=[StatutCampagne.OUVERTE, StatutCampagne.SUSPENDUE],
    ).prefetch_related('sites')

    if site is not None:
        qs = _campagnes_couvrant_site(qs, site)

    for statut in (StatutCampagne.OUVERTE, StatutCampagne.SUSPENDUE):
        candidates = qs.filter(statut=statut)
        if site is not None:
            specific = candidates.filter(
                tous_les_sites=False, sites=site
            ).order_by('-date_ouverture_reelle', '-id').first()
            if specific:
                return specific
            multi = candidates.filter(tous_les_sites=True).order_by(
                '-date_ouverture_reelle', '-id'
            ).first()
            if multi:
                return multi
            # Campagne avec sites sélectionnés incluant ce site (déjà filtré)
            any_match = candidates.order_by('-date_ouverture_reelle', '-id').first()
            if any_match:
                return any_match
        else:
            found = candidates.order_by('-date_ouverture_reelle', '-id').first()
            if found:
                return found
    return None


def _assert_dates(campagne: Campagne):
    if campagne.date_fin_prevue < campagne.date_debut_prevue:
        raise CampagneError('La date de fin prévue doit être postérieure à la date de début.')


def _assert_perimetre(campagne: Campagne):
    if campagne.tous_les_sites:
        return
    if not campagne.sites.exists():
        raise CampagneError(
            'Sélectionnez au moins un site, ou cochez « Tous les sites du tenant ».'
        )


@transaction.atomic
def planifier(campagne: Campagne, user=None):
    if campagne.statut not in (StatutCampagne.BROUILLON, StatutCampagne.PLANIFIEE):
        raise CampagneError('Seules les campagnes brouillon peuvent être planifiées.')
    _assert_dates(campagne)
    _assert_perimetre(campagne)
    campagne.statut = StatutCampagne.PLANIFIEE
    campagne.save(update_fields=['statut', 'updated_at'])
    _log_event(campagne, TypeEvenementCampagne.PLANIFICATION, 'Campagne planifiée.', user)
    return campagne


@transaction.atomic
def ouvrir(campagne: Campagne, user=None, forcer=False):
    """
    Ouvre une campagne. Refuse s'il en existe déjà une ouverte sur un périmètre
    qui se chevauche, sauf forcer=True.
    """
    if campagne.statut not in (
        StatutCampagne.BROUILLON,
        StatutCampagne.PLANIFIEE,
        StatutCampagne.SUSPENDUE,
    ):
        raise CampagneError(
            f'Impossible d\'ouvrir une campagne au statut « {campagne.get_statut_display()} ».'
        )
    _assert_dates(campagne)
    _assert_perimetre(campagne)

    qs = Campagne.objects.select_for_update().filter(
        tenant=campagne.tenant,
        statut=StatutCampagne.OUVERTE,
    ).exclude(pk=campagne.pk).prefetch_related('sites')

    conflicts = [other for other in qs if _perimetres_se_chevauchent(campagne, other)]

    if conflicts and not forcer:
        codes = ', '.join(c.code for c in conflicts)
        raise CampagneError(
            f'Une campagne est déjà ouverte sur un périmètre qui se chevauche ({codes}). '
            'Clôturez-la ou suspendez-la avant d\'en ouvrir une autre.'
        )

    if conflicts and forcer:
        for other in conflicts:
            cloturer(
                other,
                user=user,
                motif=f'Clôture automatique pour ouverture de {campagne.code}',
                forcer=True,
            )

    was_suspended = campagne.statut == StatutCampagne.SUSPENDUE
    campagne.statut = StatutCampagne.OUVERTE
    if not campagne.date_ouverture_reelle:
        campagne.date_ouverture_reelle = timezone.now()
    campagne.save(update_fields=['statut', 'date_ouverture_reelle', 'updated_at'])
    _log_event(
        campagne,
        TypeEvenementCampagne.REOUVERTURE if was_suspended else TypeEvenementCampagne.OUVERTURE,
        'Campagne réouverte.' if was_suspended else 'Campagne ouverte — les opérations peuvent y être rattachées.',
        user,
        {'perimetre': campagne.perimetre_label()},
    )
    return campagne


@transaction.atomic
def suspendre(campagne: Campagne, user=None, motif=''):
    if campagne.statut != StatutCampagne.OUVERTE:
        raise CampagneError('Seule une campagne ouverte peut être suspendue.')
    campagne.statut = StatutCampagne.SUSPENDUE
    campagne.save(update_fields=['statut', 'updated_at'])
    _log_event(
        campagne,
        TypeEvenementCampagne.SUSPENSION,
        motif or 'Campagne suspendue — nouvelles opérations bloquées.',
        user,
        {'motif': motif} if motif else {},
    )
    return campagne


@transaction.atomic
def cloturer(campagne: Campagne, user=None, motif='', forcer=False):
    if campagne.statut not in (StatutCampagne.OUVERTE, StatutCampagne.SUSPENDUE, StatutCampagne.PLANIFIEE):
        raise CampagneError('Cette campagne ne peut pas être clôturée.')

    en_cours = Pesee.objects.filter(
        campagne=campagne,
    ).exclude(
        statut__in=[StatutPesee.COMPLETEE, StatutPesee.ANNULEE, StatutPesee.REFOULEE],
    ).count()
    if en_cours and not forcer:
        raise CampagneError(
            f'{en_cours} pesée(s) encore en cours sur cette campagne. '
            'Terminez-les ou forcez la clôture.'
        )

    if not (motif or '').strip() and not forcer:
        raise CampagneError('Un motif de clôture est obligatoire.')

    campagne.statut = StatutCampagne.CLOTUREE
    campagne.date_cloture_reelle = timezone.now()
    campagne.motif_cloture = motif or campagne.motif_cloture
    campagne.save(
        update_fields=['statut', 'date_cloture_reelle', 'motif_cloture', 'updated_at']
    )
    _log_event(
        campagne,
        TypeEvenementCampagne.CLOTURE,
        motif or 'Campagne clôturée.',
        user,
        {'pesees_en_cours_restantes': en_cours},
    )
    return campagne


@transaction.atomic
def archiver(campagne: Campagne, user=None):
    if campagne.statut != StatutCampagne.CLOTUREE:
        raise CampagneError('Seule une campagne clôturée peut être archivée.')
    campagne.statut = StatutCampagne.ARCHIVEE
    campagne.save(update_fields=['statut', 'updated_at'])
    _log_event(campagne, TypeEvenementCampagne.ARCHIVAGE, 'Campagne archivée.', user)
    return campagne


def stats_campagne(campagne: Campagne) -> dict:
    pesees = Pesee.objects.filter(campagne=campagne)
    agregats = pesees.aggregate(
        total=Count('id'),
        completees=Count('id', filter=Q(statut=StatutPesee.COMPLETEE)),
        en_cours=Count(
            'id',
            filter=~Q(
                statut__in=[StatutPesee.COMPLETEE, StatutPesee.ANNULEE, StatutPesee.REFOULEE]
            ),
        ),
        refoulees=Count('id', filter=Q(statut=StatutPesee.REFOULEE)),
        poids_net_total=Sum('poids_net'),
        poids_brut_total=Sum('poids_brut'),
    )
    objectif = float(campagne.tonnage_objectif_kg or 0)
    net = float(agregats['poids_net_total'] or 0)
    return {
        **agregats,
        'poids_net_total': net,
        'poids_brut_total': float(agregats['poids_brut_total'] or 0),
        'tonnage_objectif_kg': objectif or None,
        'taux_objectif_pct': round((net / objectif) * 100, 2) if objectif else None,
        'accepte_operations': campagne.accepte_operations,
        'est_active': campagne.est_active,
        'perimetre': campagne.perimetre_label(),
    }
