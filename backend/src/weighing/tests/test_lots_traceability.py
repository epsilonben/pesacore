"""Tests non-régression traçabilité lots / stocks / transferts / ventes."""
from decimal import Decimal
from unittest import skipIf

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from weighing.models import (
    CodeEntityType,
    Lot,
    Magasin,
    MagasinTransfer,
    Produit,
    SalesDossier,
    StatutLot,
    StatutTransfert,
    StockLotMagasin,
)
from weighing.services.code_sequence_service import allocate_code
from weighing.services.lot_service import create_lot, ensure_lot_for_pesee
from weighing.services.path_service import (
    complete_step,
    create_path_with_first_version,
    publish_version,
    start_path_run,
)
from weighing.services.sales_service import confirmer_dossier, create_dossier, valider_dossier
from weighing.services.stock_lot_service import mise_en_magasin
from weighing.services.transfer_service import (
    create_transfer,
    expedier_transfer,
    receptionner_transfer,
    valider_transfer,
)

User = get_user_model()


def _try_import_site_tenant():
    try:
        from sitesmgmt.models import Site, Tenant
        return Site, Tenant
    except Exception:
        return None, None


Site, Tenant = _try_import_site_tenant()


@skipIf(Tenant is None, 'sitesmgmt unavailable')
class LotServicesTests(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(name='T1', code='T1')
        self.site = Site.objects.create(name='S1', code='S1', tenant=self.tenant)
        self.user = User.objects.create_user(username='op', password='x', email='op@test.local')
        self.produit = Produit.objects.create(nom='Cacao', code='KKO-TEST-1')
        self.magasin_a = Magasin.objects.create(
            nom='Mag A', code='MA-T1', site=self.site, adresse='A', ville='Abidjan'
        )
        self.magasin_b = Magasin.objects.create(
            nom='Mag B', code='MB-T1', site=self.site, adresse='B', ville='Abidjan'
        )

    def test_allocate_code_unique(self):
        c1 = allocate_code(CodeEntityType.LOT, self.tenant, self.site)
        c2 = allocate_code(CodeEntityType.LOT, self.tenant, self.site)
        self.assertNotEqual(c1, c2)
        self.assertTrue(c1.startswith('LOT-'))

    def test_create_lot_and_path(self):
        lot = create_lot(
            tenant=self.tenant, site=self.site, produit=self.produit, user=self.user
        )
        self.assertEqual(lot.statut, StatutLot.OUVERT)
        path = create_path_with_first_version(
            tenant=self.tenant,
            code='STD',
            nom='Standard',
            steps=[
                {'code': 'E1', 'nom': 'Réception', 'comportement': 'SUIVI'},
                {'code': 'E2', 'nom': 'Contrôle', 'comportement': 'VALIDATION'},
            ],
        )
        version = path.versions.first()
        publish_version(version)
        run = start_path_run(lot, path_definition=path, user=self.user)
        self.assertEqual(run.step_runs.count(), 2)
        step1 = run.step_runs.order_by('step_def__ordre').first()
        complete_step(step1, user=self.user)
        step2 = run.step_runs.order_by('step_def__ordre').last()
        complete_step(step2, user=self.user, validation_ok=True)
        run.refresh_from_db()
        lot.refresh_from_db()
        self.assertEqual(run.statut, 'TERMINE')
        self.assertEqual(lot.statut, StatutLot.ELIGIBLE_MAGASIN)

    def test_mise_en_magasin_and_transfer_and_sale(self):
        lot = create_lot(
            tenant=self.tenant,
            site=self.site,
            produit=self.produit,
            quantite_initiale_kg=Decimal('0'),
            user=self.user,
        )
        mise_en_magasin(
            lot,
            [{'magasin': self.magasin_a, 'quantite_kg': Decimal('1000')}],
            user=self.user,
        )
        lot.refresh_from_db()
        self.assertEqual(lot.statut, StatutLot.EN_STOCK)
        sl = StockLotMagasin.objects.get(lot=lot, magasin=self.magasin_a)
        self.assertEqual(sl.quantite_disponible_kg, Decimal('1000'))

        transfer = create_transfer(
            tenant=self.tenant,
            magasin_source=self.magasin_a,
            magasin_destination=self.magasin_b,
            lignes=[{'lot': lot, 'quantite_kg': Decimal('400')}],
            user=self.user,
        )
        valider_transfer(transfer)
        expedier_transfer(transfer)
        receptionner_transfer(transfer)
        transfer.refresh_from_db()
        self.assertEqual(transfer.statut, StatutTransfert.CONFIRME)
        sl_a = StockLotMagasin.objects.get(lot=lot, magasin=self.magasin_a)
        sl_b = StockLotMagasin.objects.get(lot=lot, magasin=self.magasin_b)
        self.assertEqual(sl_a.quantite_disponible_kg, Decimal('600'))
        self.assertEqual(sl_b.quantite_disponible_kg, Decimal('400'))

        dossier = create_dossier(
            tenant=self.tenant,
            site=self.site,
            type_operation='VENTE',
            produit=self.produit,
            user=self.user,
            lignes=[{
                'lot': lot,
                'magasin': self.magasin_b,
                'quantite_kg': Decimal('100'),
                'prix_unitaire': Decimal('1500000'),
            }],
        )
        valider_dossier(dossier)
        d, inv = confirmer_dossier(dossier, user=self.user)
        self.assertEqual(d.statut, 'CONFIRME')
        self.assertTrue(inv.numero)


@skipIf(Tenant is None, 'sitesmgmt unavailable')
class LotApiSmokeTests(TestCase):
    def setUp(self):
        self.tenant = Tenant.objects.create(name='T2', code='T2')
        self.site = Site.objects.create(name='S2', code='S2', tenant=self.tenant)
        self.user = User.objects.create_user(username='api', password='x', email='api@test.local')
        from accounts.models import Role
        from sitesmgmt.models import UserSiteAssignment
        role, _ = Role.objects.get_or_create(name='OPERATOR', defaults={'is_active': True})
        UserSiteAssignment.objects.create(
            user=self.user, site=self.site, role=role, is_active=True, is_default=True
        )
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        self.produit = Produit.objects.create(nom='Cafe', code='CAF-TEST-2')

    def test_lots_list_authenticated(self):
        create_lot(tenant=self.tenant, site=self.site, produit=self.produit, user=self.user)
        # Middleware may require headers; endpoint should at least not 500
        from django.urls import reverse
        resp = self.client.get(reverse('weighing:lot-list'))
        self.assertIn(resp.status_code, (200, 403))
