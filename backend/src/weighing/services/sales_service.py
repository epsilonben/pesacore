"""Dossiers vente/export, tarification, facture, sorties stock."""
from __future__ import annotations

from decimal import Decimal

from django.db import transaction
from django.utils import timezone

from weighing.models import (
    CodeEntityType,
    DEFAULT_EXPORT_STEPS,
    Invoice,
    ModeTarification,
    SalesDossier,
    SalesDossierLine,
    SalesPathStepRun,
    StatutDossierCommercial,
    StatutLot,
    StatutStepRun,
    TypeDossierCommercial,
    TypeEvenementLot,
)
from weighing.services.code_sequence_service import allocate_code
from weighing.services.lot_service import LotError, log_lot_event, set_lot_statut
from weighing.services.stock_lot_service import (
    consume_reservation,
    release_reservation,
    reserve_stock,
)


class SalesError(LotError):
    pass


def _line_amount(qty_kg: Decimal, mode: str, prix_unitaire: Decimal, montant_forfait: Decimal) -> Decimal:
    if mode == ModeTarification.FORFAIT:
        return Decimal(str(montant_forfait or 0))
    # TONNAGE: prix par tonne
    tonnes = Decimal(str(qty_kg)) / Decimal('1000')
    return (tonnes * Decimal(str(prix_unitaire or 0))).quantize(Decimal('0.01'))


@transaction.atomic
def create_dossier(
    *,
    tenant,
    site,
    type_operation,
    client=None,
    produit=None,
    mode_tarification=ModeTarification.TONNAGE,
    reference_contrat='',
    observations='',
    user=None,
    lignes=None,
    init_export_steps=True,
) -> SalesDossier:
    numero = allocate_code(CodeEntityType.DOSSIER, tenant, site)
    dossier = SalesDossier.objects.create(
        numero=numero,
        type_operation=type_operation,
        tenant=tenant,
        site=site,
        client=client,
        produit=produit,
        reference_contrat=reference_contrat or '',
        mode_tarification=mode_tarification,
        observations=observations or '',
        responsable=user if getattr(user, 'is_authenticated', False) else None,
        created_by=user if getattr(user, 'is_authenticated', False) else None,
        statut=StatutDossierCommercial.BROUILLON,
    )

    for line in lignes or []:
        add_line(
            dossier,
            lot=line['lot'],
            magasin=line['magasin'],
            quantite_kg=line['quantite_kg'],
            prix_unitaire=line.get('prix_unitaire', 0),
            montant_forfait=line.get('montant_forfait', 0),
            mode=line.get('mode_tarification', mode_tarification),
            user=user,
            reserve=False,
        )

    if init_export_steps and type_operation == TypeDossierCommercial.EXPORTATION:
        for i, (code, nom) in enumerate(DEFAULT_EXPORT_STEPS, start=1):
            SalesPathStepRun.objects.create(
                dossier=dossier,
                code=code,
                nom=nom,
                ordre=i,
            )

    recalculate_totals(dossier)
    return dossier


@transaction.atomic
def add_line(
    dossier: SalesDossier,
    *,
    lot,
    magasin,
    quantite_kg,
    prix_unitaire=0,
    montant_forfait=0,
    mode=None,
    user=None,
    reserve=True,
) -> SalesDossierLine:
    if dossier.statut not in (
        StatutDossierCommercial.BROUILLON,
        StatutDossierCommercial.EN_ATTENTE,
        StatutDossierCommercial.VALIDE,
    ):
        raise SalesError('Dossier non modifiable')

    qty = Decimal(str(quantite_kg))
    mode = mode or dossier.mode_tarification
    pu = Decimal(str(prix_unitaire or 0))
    forfait = Decimal(str(montant_forfait or 0))
    montant = _line_amount(qty, mode, pu, forfait)

    line = SalesDossierLine.objects.create(
        dossier=dossier,
        lot=lot,
        magasin=magasin,
        quantite_kg=qty,
        prix_unitaire=pu,
        montant_ligne=montant,
        mode_tarification_applique=mode,
        tariff_snapshot={
            'mode': mode,
            'prix_unitaire': str(pu),
            'montant_forfait': str(forfait),
            'at': timezone.now().isoformat(),
        },
    )
    if reserve:
        reserve_stock(lot, magasin, qty)
        set_lot_statut(lot, StatutLot.RESERVE, user=user, message=f'Réservé dossier {dossier.numero}')
        log_lot_event(
            lot,
            TypeEvenementLot.VENTE,
            f'Ligne dossier {dossier.numero}: {qty} kg',
            user=user,
            metadata={'dossier_id': str(dossier.id)},
        )
    recalculate_totals(dossier)
    return line


def recalculate_totals(dossier: SalesDossier) -> SalesDossier:
    total = sum((l.montant_ligne for l in dossier.lignes.all()), Decimal('0'))
    taxes = dossier.montant_taxes or Decimal('0')
    dossier.montant_total = total
    dossier.montant_net = total + taxes
    dossier.save(update_fields=['montant_total', 'montant_net', 'updated_at'])
    return dossier


@transaction.atomic
def valider_dossier(dossier: SalesDossier, user=None) -> SalesDossier:
    if dossier.statut != StatutDossierCommercial.BROUILLON:
        raise SalesError('Seul un brouillon peut être validé')
    if not dossier.lignes.exists():
        raise SalesError('Dossier sans lignes')
    # Réserver si pas encore fait
    for line in dossier.lignes.select_related('lot', 'magasin'):
        try:
            reserve_stock(line.lot, line.magasin, line.quantite_kg)
            set_lot_statut(
                line.lot, StatutLot.RESERVE, user=user,
                message=f'Réservé dossier {dossier.numero}',
            )
        except Exception:
            # Déjà réservé à l'ajout
            pass
    dossier.statut = StatutDossierCommercial.VALIDE
    dossier.save(update_fields=['statut', 'updated_at'])
    return dossier


@transaction.atomic
def confirmer_dossier(dossier: SalesDossier, user=None, tax_rate: Decimal = Decimal('0')) -> tuple:
    """Confirme, sort les stocks réservés, génère facture."""
    if dossier.statut not in (
        StatutDossierCommercial.VALIDE,
        StatutDossierCommercial.EN_COURS,
        StatutDossierCommercial.PARTIEL,
    ):
        raise SalesError('Dossier non validé')

    for line in dossier.lignes.select_related('lot', 'magasin'):
        consume_reservation(
            line.lot,
            line.magasin,
            line.quantite_kg,
            user=user,
            type_mouvement='VENTE',
            observations=f'Dossier {dossier.numero}',
        )
        log_lot_event(
            line.lot,
            TypeEvenementLot.VENTE,
            f'Sortie confirmée dossier {dossier.numero}',
            user=user,
        )

    taxes = (dossier.montant_total * Decimal(str(tax_rate))).quantize(Decimal('0.01'))
    dossier.montant_taxes = taxes
    dossier.montant_net = dossier.montant_total + taxes
    dossier.statut = StatutDossierCommercial.CONFIRME
    dossier.confirmed_at = timezone.now()
    dossier.save(update_fields=[
        'montant_taxes', 'montant_net', 'statut', 'confirmed_at', 'updated_at',
    ])

    invoice = generate_invoice(dossier, user=user)
    return dossier, invoice


@transaction.atomic
def annuler_dossier(dossier: SalesDossier, user=None) -> SalesDossier:
    if dossier.statut == StatutDossierCommercial.CONFIRME:
        raise SalesError('Dossier confirmé — annulation via régularisation')
    for line in dossier.lignes.select_related('lot', 'magasin'):
        try:
            release_reservation(line.lot, line.magasin, line.quantite_kg)
        except Exception:
            pass
    dossier.statut = StatutDossierCommercial.ANNULE
    dossier.save(update_fields=['statut', 'updated_at'])
    return dossier


def generate_invoice(dossier: SalesDossier, user=None) -> Invoice:
    numero = allocate_code(CodeEntityType.FACTURE, dossier.tenant, dossier.site)
    return Invoice.objects.create(
        numero=numero,
        dossier=dossier,
        tenant=dossier.tenant,
        montant_ht=dossier.montant_total,
        montant_taxes=dossier.montant_taxes,
        montant_ttc=dossier.montant_net,
        devise=dossier.devise,
        snapshot={
            'dossier': dossier.numero,
            'lignes': [
                {
                    'lot': l.lot.code,
                    'quantite_kg': str(l.quantite_kg),
                    'montant': str(l.montant_ligne),
                    'tarif': l.tariff_snapshot,
                }
                for l in dossier.lignes.select_related('lot')
            ],
        },
        created_by=user if getattr(user, 'is_authenticated', False) else None,
    )


@transaction.atomic
def complete_sales_step(step: SalesPathStepRun, user=None, commentaires='') -> SalesPathStepRun:
    step.statut = StatutStepRun.COMPLETED
    step.date_realisation = timezone.localdate()
    step.responsable = user if getattr(user, 'is_authenticated', False) else None
    if commentaires:
        step.commentaires = commentaires
    step.save()
    dossier = step.dossier
    if dossier.statut == StatutDossierCommercial.VALIDE:
        dossier.statut = StatutDossierCommercial.EN_COURS
        dossier.save(update_fields=['statut', 'updated_at'])
    return step
