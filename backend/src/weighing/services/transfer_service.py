"""Transferts magasin ↔ magasin par lots."""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from weighing.models import (
    CodeEntityType,
    MagasinTransfer,
    MagasinTransferLine,
    StatutTransfert,
    TypeEvenementLot,
)
from weighing.services.code_sequence_service import allocate_code
from weighing.services.lot_service import LotError, log_lot_event
from weighing.services.stock_lot_service import (
    StockLotError,
    apply_lot_stock_movement,
    get_or_create_stock_lot,
)


class TransferError(LotError):
    pass


@transaction.atomic
def create_transfer(
    *,
    tenant,
    magasin_source,
    magasin_destination,
    lignes,
    user=None,
    observations='',
    date_transfert=None,
) -> MagasinTransfer:
    src_id = getattr(magasin_source, 'pk', magasin_source)
    dst_id = getattr(magasin_destination, 'pk', magasin_destination)
    if src_id == dst_id:
        raise TransferError('Source et destination doivent être distincts')
    if not lignes:
        raise TransferError('Au moins une ligne requise')

    ref = allocate_code(CodeEntityType.TRANSFERT, tenant)
    transfer = MagasinTransfer.objects.create(
        reference=ref,
        tenant=tenant,
        magasin_source=magasin_source,
        magasin_destination=magasin_destination,
        statut=StatutTransfert.BROUILLON,
        date_transfert=date_transfert or timezone.localdate(),
        responsable=user if getattr(user, 'is_authenticated', False) else None,
        observations=observations or '',
        created_by=user if getattr(user, 'is_authenticated', False) else None,
    )
    for line in lignes:
        lot = line['lot']
        qty = Decimal(str(line['quantite_kg']))
        MagasinTransferLine.objects.create(
            transfer=transfer,
            lot=lot,
            produit=lot.produit,
            quantite_kg=qty,
        )
    return transfer


@transaction.atomic
def valider_transfer(transfer: MagasinTransfer, user=None) -> MagasinTransfer:
    if transfer.statut != StatutTransfert.BROUILLON:
        raise TransferError('Seul un brouillon peut être validé')
    if not transfer.lignes.exists():
        raise TransferError('Transfert sans lignes')
    transfer.statut = StatutTransfert.VALIDE
    transfer.save(update_fields=['statut', 'updated_at'])
    return transfer


@transaction.atomic
def expedier_transfer(transfer: MagasinTransfer, user=None) -> MagasinTransfer:
    if transfer.statut not in (StatutTransfert.VALIDE, StatutTransfert.BROUILLON):
        raise TransferError('Statut incompatible pour expédition')
    for line in transfer.lignes.select_related('lot'):
        sl = get_or_create_stock_lot(line.lot, transfer.magasin_source)
        dispo = sl.quantite_disponible_kg or Decimal('0')
        if dispo < line.quantite_kg:
            raise StockLotError(
                f'Stock insuffisant pour lot {line.lot.code} '
                f'({dispo} < {line.quantite_kg})'
            )
        apply_lot_stock_movement(
            lot=line.lot,
            quantite_kg=line.quantite_kg,
            sens='SORTIE',
            magasin_source=transfer.magasin_source,
            user=user,
            type_mouvement='TRANSFERT_SORTIE',
            observations=f'Transfert {transfer.reference}',
        )
        dest_sl = get_or_create_stock_lot(line.lot, transfer.magasin_destination)
        dest_sl.quantite_en_transit_kg = (
            dest_sl.quantite_en_transit_kg or Decimal('0')
        ) + line.quantite_kg
        dest_sl.save(update_fields=['quantite_en_transit_kg', 'updated_at'])
        log_lot_event(
            line.lot,
            TypeEvenementLot.TRANSFERT,
            f'Expédié {line.quantite_kg} kg via {transfer.reference}',
            user=user,
            metadata={'transfer_id': str(transfer.id)},
        )

    transfer.statut = StatutTransfert.EXPEDIE
    transfer.expedie_at = timezone.now()
    transfer.save(update_fields=['statut', 'expedie_at', 'updated_at'])
    return transfer


@transaction.atomic
def receptionner_transfer(transfer: MagasinTransfer, user=None) -> MagasinTransfer:
    if transfer.statut != StatutTransfert.EXPEDIE:
        raise TransferError('Seul un transfert expédié peut être réceptionné')

    for line in transfer.lignes.select_related('lot'):
        dest_sl = get_or_create_stock_lot(line.lot, transfer.magasin_destination)
        transit = dest_sl.quantite_en_transit_kg or Decimal('0')
        dest_sl.quantite_en_transit_kg = max(Decimal('0'), transit - line.quantite_kg)
        dest_sl.save(update_fields=['quantite_en_transit_kg', 'updated_at'])

        apply_lot_stock_movement(
            lot=line.lot,
            quantite_kg=line.quantite_kg,
            sens='ENTREE',
            magasin_destination=transfer.magasin_destination,
            user=user,
            type_mouvement='TRANSFERT_ENTREE',
            observations=f'Réception transfert {transfer.reference}',
        )
        log_lot_event(
            line.lot,
            TypeEvenementLot.TRANSFERT,
            f'Reçu {line.quantite_kg} kg via {transfer.reference}',
            user=user,
            metadata={'transfer_id': str(transfer.id)},
        )

    transfer.statut = StatutTransfert.CONFIRME
    transfer.recu_at = timezone.now()
    transfer.save(update_fields=['statut', 'recu_at', 'updated_at'])
    return transfer


@transaction.atomic
def annuler_transfer(transfer: MagasinTransfer, user=None) -> MagasinTransfer:
    if transfer.statut in (StatutTransfert.CONFIRME, StatutTransfert.RECU):
        raise TransferError('Transfert déjà réceptionné — régularisation manuelle requise')
    if transfer.statut == StatutTransfert.EXPEDIE:
        for line in transfer.lignes.select_related('lot'):
            dest_sl = get_or_create_stock_lot(line.lot, transfer.magasin_destination)
            transit = dest_sl.quantite_en_transit_kg or Decimal('0')
            dest_sl.quantite_en_transit_kg = max(Decimal('0'), transit - line.quantite_kg)
            dest_sl.save(update_fields=['quantite_en_transit_kg', 'updated_at'])
            apply_lot_stock_movement(
                lot=line.lot,
                quantite_kg=line.quantite_kg,
                sens='ENTREE',
                magasin_destination=transfer.magasin_source,
                user=user,
                type_mouvement='TRANSFERT_ANNULATION',
                observations=f'Annulation {transfer.reference}',
            )
    transfer.statut = StatutTransfert.ANNULE
    transfer.save(update_fields=['statut', 'updated_at'])
    return transfer
