"""Services métier Lots + rattachement hybride aux pesées."""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from weighing.models import (
    CodeEntityType,
    Lot,
    LotEvent,
    StatutLot,
    TypeEvenementLot,
    Pesee,
)
from weighing.services.code_sequence_service import allocate_code


class LotError(Exception):
    """Erreur métier lot."""


def log_lot_event(lot, type_evenement, message, user=None, metadata=None):
    return LotEvent.objects.create(
        lot=lot,
        type_evenement=type_evenement,
        message=message,
        auteur=user if getattr(user, 'is_authenticated', False) else None,
        metadata=metadata or {},
    )


def create_lot(
    *,
    tenant,
    site,
    produit=None,
    fournisseur=None,
    provenance='',
    notes='',
    quantite_initiale_kg=None,
    code=None,
    user=None,
    statut=StatutLot.OUVERT,
    type_operation=None,
) -> Lot:
    from weighing.models import TypeOperation

    if not tenant:
        raise LotError('Tenant requis pour créer un lot')
    if not site:
        raise LotError('Site requis pour créer un lot')

    if not code:
        code = allocate_code(CodeEntityType.LOT, tenant, site)

    qty = Decimal(str(quantite_initiale_kg or 0))
    op = type_operation or TypeOperation.RECEPTION
    if op not in TypeOperation.values:
        raise LotError(f'Type d’opération invalide : {op}')
    lot = Lot.objects.create(
        code=code,
        tenant=tenant,
        site=site,
        produit=produit,
        fournisseur=fournisseur,
        provenance=provenance or '',
        notes=notes or '',
        type_operation=op,
        quantite_initiale_kg=qty,
        quantite_disponible_kg=qty,
        statut=statut,
        created_by=user if getattr(user, 'is_authenticated', False) else None,
    )
    log_lot_event(
        lot,
        TypeEvenementLot.CREATION,
        f'Lot {lot.code} créé',
        user=user,
        metadata={'statut': lot.statut},
    )
    return lot


def set_lot_statut(lot: Lot, statut: str, user=None, message=None) -> Lot:
    old = lot.statut
    if old == statut:
        return lot
    lot.statut = statut
    lot.save(update_fields=['statut', 'updated_at'])
    log_lot_event(
        lot,
        TypeEvenementLot.STATUT,
        message or f'Statut {old} → {statut}',
        user=user,
        metadata={'from': old, 'to': statut},
    )
    return lot


@transaction.atomic
def ensure_lot_for_pesee(pesee: Pesee, lot_id=None, user=None) -> Lot:
    """
    Mode hybride : rattache un lot existant si fourni, sinon auto-crée.
    Met à jour pesee.lot et synchronise numero_lot (legacy).
    """
    if lot_id:
        lot = Lot.objects.select_for_update().filter(pk=lot_id).first()
        if not lot:
            raise LotError(f'Lot {lot_id} introuvable')
        if pesee.tenant_id and lot.tenant_id != pesee.tenant_id:
            raise LotError('Lot hors tenant de la pesée')
    elif pesee.lot_id:
        return pesee.lot
    else:
        # Réutiliser un lot existant si numero_lot libre correspond
        tenant = pesee.tenant or (pesee.site.tenant if pesee.site_id else None)
        site = pesee.site
        if not tenant or not site:
            raise LotError('Impossible de créer un lot : tenant/site manquants sur la pesée')

        if pesee.numero_lot:
            existing = Lot.objects.filter(tenant=tenant, code=pesee.numero_lot).first()
            if existing:
                lot = existing
            else:
                lot = create_lot(
                    tenant=tenant,
                    site=site,
                    produit=pesee.produit,
                    fournisseur=pesee.fournisseur,
                    provenance=pesee.provenance or '',
                    code=pesee.numero_lot,
                    user=user,
                )
        else:
            lot = create_lot(
                tenant=tenant,
                site=site,
                produit=pesee.produit,
                fournisseur=pesee.fournisseur,
                provenance=pesee.provenance or '',
                user=user,
            )

    pesee.lot = lot
    if not pesee.numero_lot:
        pesee.numero_lot = lot.code
    pesee.save(update_fields=['lot', 'numero_lot'])

    net = pesee.poids_net or Decimal('0')
    if net > 0 and lot.quantite_initiale_kg == 0:
        lot.quantite_initiale_kg = net
        lot.quantite_disponible_kg = net
        lot.save(update_fields=['quantite_initiale_kg', 'quantite_disponible_kg', 'updated_at'])

    log_lot_event(
        lot,
        TypeEvenementLot.PESEE,
        f'Pesée {pesee.reference} rattachée',
        user=user,
        metadata={'pesee_id': pesee.id, 'reference': pesee.reference},
    )
    return lot


def backfill_lots_from_pesees(batch_size=500):
    """Crée un Lot par numero_lot distinct (ou par pesée) et rattache."""
    created = 0
    linked = 0
    qs = Pesee.objects.filter(lot__isnull=True).select_related(
        'tenant', 'site', 'produit', 'fournisseur'
    ).order_by('id')
    for pesee in qs.iterator(chunk_size=batch_size):
        try:
            ensure_lot_for_pesee(pesee)
            linked += 1
            created += 1  # approx — create_lot only when new
        except LotError:
            continue
    return {'linked': linked, 'processed': linked}
