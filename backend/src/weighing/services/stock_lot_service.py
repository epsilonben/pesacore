"""Stock par lot × magasin + sync stock agrégé produit×magasin."""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction

from weighing.models import (
    Lot,
    Magasin,
    MouvementStock,
    StatutLot,
    StockLotMagasin,
    TypeEvenementLot,
)
from weighing.services.lot_service import LotError, log_lot_event, set_lot_statut


class StockLotError(LotError):
    pass


def get_or_create_stock_lot(lot: Lot, magasin: Magasin) -> StockLotMagasin:
    obj, _ = StockLotMagasin.objects.get_or_create(lot=lot, magasin=magasin)
    return obj


@transaction.atomic
def apply_lot_stock_movement(
    *,
    lot: Lot,
    quantite_kg: Decimal,
    sens: str,
    magasin_source=None,
    magasin_destination=None,
    pesee=None,
    user=None,
    type_mouvement='MISE_EN_MAGASIN',
    observations='',
    sync_aggregate=True,
) -> MouvementStock:
    qty = Decimal(str(quantite_kg))
    if qty <= 0:
        raise StockLotError('Quantité doit être positive')

    if sens == 'ENTREE':
        if not magasin_destination:
            raise StockLotError('Magasin destination requis')
        sl = get_or_create_stock_lot(lot, magasin_destination)
        sl.quantite_disponible_kg = (sl.quantite_disponible_kg or Decimal('0')) + qty
        sl.save(update_fields=['quantite_disponible_kg', 'updated_at'])
        lot.quantite_disponible_kg = (lot.quantite_disponible_kg or Decimal('0')) + qty
        lot.save(update_fields=['quantite_disponible_kg', 'updated_at'])

    elif sens == 'SORTIE':
        if not magasin_source:
            raise StockLotError('Magasin source requis')
        sl = get_or_create_stock_lot(lot, magasin_source)
        dispo = sl.quantite_disponible_kg or Decimal('0')
        if dispo < qty:
            raise StockLotError(
                f'Stock lot insuffisant ({dispo} kg disponibles, {qty} demandés)'
            )
        sl.quantite_disponible_kg = dispo - qty
        sl.save(update_fields=['quantite_disponible_kg', 'updated_at'])
        lot.quantite_disponible_kg = max(
            Decimal('0'), (lot.quantite_disponible_kg or Decimal('0')) - qty
        )
        lot.save(update_fields=['quantite_disponible_kg', 'updated_at'])
    else:
        raise StockLotError(f'Sens inconnu: {sens}')

    if not lot.produit_id:
        raise StockLotError('Lot sans produit — impossible de créer un mouvement')

    mouvement = MouvementStock.objects.create(
        produit=lot.produit,
        pesee=pesee,
        lot=lot,
        magasin_source=magasin_source,
        magasin_destination=magasin_destination,
        sens=sens,
        quantite=qty,
        operateur=user if getattr(user, 'is_authenticated', False) else None,
        observations=observations or '',
        numero_lot=lot.code,
        type_mouvement=type_mouvement,
    )
    if sync_aggregate:
        mouvement.mettre_a_jour_stock()

    log_lot_event(
        lot,
        TypeEvenementLot.STOCK,
        f'{sens} {qty} kg ({type_mouvement})',
        user=user,
        metadata={
            'mouvement_id': mouvement.id,
            'sens': sens,
            'quantite': str(qty),
            'type_mouvement': type_mouvement,
        },
    )
    return mouvement


@transaction.atomic
def mise_en_magasin(
    lot: Lot,
    repartition: list,
    *,
    user=None,
    observations='',
) -> list:
    """
    repartition: [{magasin_id|magasin, quantite_kg}, ...]
    Marque le lot EN_STOCK.
    """
    total = sum(Decimal(str(r.get('quantite_kg', 0))) for r in repartition)
    if total <= 0:
        raise StockLotError('Répartition vide')

    mouvements = []
    for item in repartition:
        magasin = item.get('magasin')
        if magasin is None:
            magasin = Magasin.objects.filter(pk=item.get('magasin_id')).first()
        if not magasin:
            raise StockLotError('Magasin invalide dans la répartition')
        qty = Decimal(str(item['quantite_kg']))
        mv = apply_lot_stock_movement(
            lot=lot,
            quantite_kg=qty,
            sens='ENTREE',
            magasin_destination=magasin,
            user=user,
            type_mouvement='MISE_EN_MAGASIN',
            observations=observations,
        )
        mouvements.append(mv)

    set_lot_statut(lot, StatutLot.EN_STOCK, user=user, message='Mise en magasin')
    return mouvements


@transaction.atomic
def reserve_stock(lot: Lot, magasin: Magasin, quantite_kg: Decimal) -> StockLotMagasin:
    qty = Decimal(str(quantite_kg))
    sl = get_or_create_stock_lot(lot, magasin)
    if (sl.quantite_disponible_kg or 0) < qty:
        raise StockLotError('Quantité disponible insuffisante pour réservation')
    sl.quantite_disponible_kg -= qty
    sl.quantite_reservee_kg = (sl.quantite_reservee_kg or Decimal('0')) + qty
    sl.save(update_fields=['quantite_disponible_kg', 'quantite_reservee_kg', 'updated_at'])
    return sl


@transaction.atomic
def release_reservation(lot: Lot, magasin: Magasin, quantite_kg: Decimal) -> StockLotMagasin:
    qty = Decimal(str(quantite_kg))
    sl = get_or_create_stock_lot(lot, magasin)
    reserved = sl.quantite_reservee_kg or Decimal('0')
    if reserved < qty:
        raise StockLotError('Réservation insuffisante')
    sl.quantite_reservee_kg = reserved - qty
    sl.quantite_disponible_kg = (sl.quantite_disponible_kg or Decimal('0')) + qty
    sl.save(update_fields=['quantite_disponible_kg', 'quantite_reservee_kg', 'updated_at'])
    return sl


@transaction.atomic
def consume_reservation(
    lot: Lot,
    magasin: Magasin,
    quantite_kg: Decimal,
    *,
    user=None,
    type_mouvement='VENTE',
    observations='',
) -> MouvementStock:
    """Sortie depuis stock réservé (vente confirmée)."""
    qty = Decimal(str(quantite_kg))
    sl = get_or_create_stock_lot(lot, magasin)
    reserved = sl.quantite_reservee_kg or Decimal('0')
    if reserved < qty:
        raise StockLotError('Réservation insuffisante pour sortie')
    sl.quantite_reservee_kg = reserved - qty
    sl.save(update_fields=['quantite_reservee_kg', 'updated_at'])
    lot.quantite_disponible_kg = max(
        Decimal('0'), (lot.quantite_disponible_kg or Decimal('0')) - qty
    )
    lot.save(update_fields=['quantite_disponible_kg', 'updated_at'])

    if not lot.produit_id:
        raise StockLotError('Lot sans produit')

    mouvement = MouvementStock.objects.create(
        produit=lot.produit,
        lot=lot,
        magasin_source=magasin,
        sens='SORTIE',
        quantite=qty,
        operateur=user if getattr(user, 'is_authenticated', False) else None,
        observations=observations or '',
        numero_lot=lot.code,
        type_mouvement=type_mouvement,
    )
    mouvement.mettre_a_jour_stock()
    log_lot_event(
        lot,
        TypeEvenementLot.STOCK,
        f'SORTIE réservée {qty} kg ({type_mouvement})',
        user=user,
        metadata={'mouvement_id': mouvement.id},
    )
    return mouvement
