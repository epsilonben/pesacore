"""
Tests d'isolation multi-tenant / multi-site.
Données fictives uniquement, base de test Django isolée.
"""
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Role
from pont_bascule.models import PontBascule
from sitesmgmt.models import Site, Tenant, UserSiteAssignment
from weighing.models import Camion, Chauffeur, Client, Fournisseur, Pesee, Produit, TypeProduit

User = get_user_model()


class MultiTenantIsolationTests(APITestCase):
    def setUp(self):
        self.role, _ = Role.objects.get_or_create(
            name='OPERATOR', defaults={'description': 'Opérateur', 'is_active': True}
        )

        self.tenant_a = Tenant.objects.create(name='Tenant Alpha', code='ALPHA', is_active=True)
        self.tenant_b = Tenant.objects.create(name='Tenant Beta', code='BETA', is_active=True)
        self.site_a1 = Site.objects.create(
            tenant=self.tenant_a, name='Alpha Nord', code='A1', is_active=True
        )
        self.site_a2 = Site.objects.create(
            tenant=self.tenant_a, name='Alpha Sud', code='A2', is_active=True
        )
        self.site_b1 = Site.objects.create(
            tenant=self.tenant_b, name='Beta Unique', code='B1', is_active=True
        )

        self.user_a = User.objects.create_user(
            username='alpha.op', email='alpha.op@example.test', password='pass-alpha'
        )
        self.user_a_site2 = User.objects.create_user(
            username='alpha.s2', email='alpha.s2@example.test', password='pass-alpha2'
        )
        self.user_b = User.objects.create_user(
            username='beta.op', email='beta.op@example.test', password='pass-beta'
        )
        self.platform = User.objects.create_user(
            username='platform.admin',
            email='platform.admin@example.test',
            password='pass-platform',
            is_staff=True,
            is_superuser=True,
        )
        self.inactive = User.objects.create_user(
            username='inactive.user',
            email='inactive.user@example.test',
            password='pass-inactive',
            is_active=False,
        )

        UserSiteAssignment.objects.create(
            user=self.user_a, site=self.site_a1, role=self.role, is_active=True, is_default=True
        )
        UserSiteAssignment.objects.create(
            user=self.user_a_site2, site=self.site_a2, role=self.role, is_active=True, is_default=True
        )
        UserSiteAssignment.objects.create(
            user=self.user_b, site=self.site_b1, role=self.role, is_active=True, is_default=True
        )

        self.produit = Produit.objects.create(
            code='ISO-PROD', nom='Produit isolation', type=TypeProduit.ANACARDE
        )
        self.camion = Camion.objects.create(
            immatriculation='ISO123',
            marque='Test',
            modele='Iso',
            capacite=Decimal('10000.00'),
            proprietaire='Iso',
        )
        self.chauffeur = Chauffeur.objects.create(
            nom='Kone', prenom='Awa', permis='ISO-PERM', telephone='000'
        )
        self.fournisseur = Fournisseur.objects.create(
            code_supplier='ISO-F',
            nom='Fournisseur Iso',
            cooperative='Coop',
            adresse='Adresse',
            contact='Contact',
            email='fournisseur.iso@example.test',
        )
        self.pont_a = PontBascule.objects.create(
            name='Pont Alpha', site=self.site_a1, tenant=self.tenant_a, status='active'
        )
        self.pont_b = PontBascule.objects.create(
            name='Pont Beta', site=self.site_b1, tenant=self.tenant_b, status='active'
        )

        self.pesee_a = Pesee.objects.create(
            reference='ISO-A-001',
            poids_brut=Decimal('1200.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_a,
            agent=self.user_a,
            tenant=self.tenant_a,
            site=self.site_a1,
        )
        self.pesee_b = Pesee.objects.create(
            reference='ISO-B-001',
            poids_brut=Decimal('1300.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_b,
            agent=self.user_b,
            tenant=self.tenant_b,
            site=self.site_b1,
        )
        self.client_a = Client.objects.create(
            code_client='ISO-CA',
            nom='Client Alpha',
            tenant=self.tenant_a,
            site=self.site_a1,
        )
        self.client_b = Client.objects.create(
            code_client='ISO-CB',
            nom='Client Beta',
            tenant=self.tenant_b,
            site=self.site_b1,
        )

    def _auth(self, user, site=None, tenant=None):
        client = APIClient()
        client.force_authenticate(user=user)
        headers = {}
        if site is not None:
            headers['HTTP_X_SITE_ID'] = str(site.id)
            headers['HTTP_X_TENANT_ID'] = str(site.tenant_id)
        elif tenant is not None:
            headers['HTTP_X_TENANT_ID'] = str(tenant.id)
        return client, headers

    def _list_ids(self, response):
        data = response.data
        if isinstance(data, dict):
            if 'results' in data:
                data = data['results']
            elif 'data' in data:
                data = data['data']
        if isinstance(data, dict) and 'results' in data:
            data = data['results']
        return {item['id'] for item in data}

    def test_unauthenticated_pesees_are_rejected(self):
        response = self.client.get(reverse('weighing:pesee-list'))
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_public_access_request_stays_open(self):
        response = self.client.post(
            '/api/v1/public/contact/',
            {
                'first_name': 'Visiteur',
                'last_name': 'Test',
                'email': 'visiteur@example.test',
                'subject': 'Demande fictive',
                'message': 'Message de test isolation',
                'privacy_accepted': True,
            },
            format='json',
        )
        self.assertNotEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_login_and_refresh_remain_public(self):
        login = self.client.post(
            reverse('login'),
            {'username': 'alpha.op', 'password': 'pass-alpha'},
            format='json',
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        refresh = login.data['data']['refresh_token']
        refreshed = self.client.post(reverse('refresh_token'), {'refresh': refresh}, format='json')
        self.assertEqual(refreshed.status_code, status.HTTP_200_OK)

    def test_inactive_user_cannot_login(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'inactive.user', 'password': 'pass-inactive'},
            format='json',
        )
        self.assertIn(response.status_code, (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN))

    def test_inactive_user_cannot_refresh(self):
        token = RefreshToken.for_user(self.inactive)
        response = self.client.post(
            reverse('refresh_token'), {'refresh': str(token)}, format='json'
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_user_a_sees_only_tenant_a_pesees(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get(reverse('weighing:pesee-list'), **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = self._list_ids(response)
        self.assertIn(self.pesee_a.id, ids)
        self.assertNotIn(self.pesee_b.id, ids)

    def test_user_b_cannot_retrieve_tenant_a_pesee(self):
        client, headers = self._auth(self.user_b, self.site_b1)
        response = client.get(
            reverse('weighing:pesee-detail', args=[self.pesee_a.id]), **headers
        )
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_forged_site_header_does_not_leak_other_tenant(self):
        client, _ = self._auth(self.user_a)
        response = client.get(
            reverse('weighing:pesee-list'),
            HTTP_X_TENANT_ID=str(self.tenant_b.id),
            HTTP_X_SITE_ID=str(self.site_b1.id),
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = self._list_ids(response)
        self.assertNotIn(self.pesee_b.id, ids)

    def test_site_isolation_inside_same_tenant(self):
        client, headers = self._auth(self.user_a_site2, self.site_a2)
        response = client.get(reverse('weighing:pesee-list'), **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = self._list_ids(response)
        self.assertNotIn(self.pesee_a.id, ids)

    def test_statistics_are_tenant_scoped(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get(reverse('weighing:pesee-statistiques'), **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        data = response.data.get('data', response.data)
        self.assertEqual(data['total_pesees'], 1)

    def test_ponts_are_tenant_scoped(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get('/api/v1/pont-bascule/ponts-bascule/', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data
        if isinstance(payload, dict):
            payload = payload.get('results', payload.get('data', payload))
        names = {item['name'] for item in payload}
        self.assertIn('Pont Alpha', names)
        self.assertNotIn('Pont Beta', names)

    def test_platform_sync_roles_requires_auth(self):
        response = self.client.post('/api/v1/platform/sync-roles/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_debug_tenant_users_requires_staff(self):
        login = self.client.post(
            reverse('login'),
            {'username': 'alpha.op', 'password': 'pass-alpha'},
            format='json',
        )
        self.assertEqual(login.status_code, status.HTTP_200_OK)
        token = login.data['data']['access_token']
        response = self.client.get(
            f'/api/v1/platform/debug/tenant-users/{self.tenant_a.id}/',
            HTTP_AUTHORIZATION=f'Bearer {token}',
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_operator_cannot_list_foreign_tenants(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get('/api/v1/sites/tenants/', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data.get('data', response.data)
        codes = {item['code'] for item in payload}
        self.assertIn('ALPHA', codes)
        self.assertNotIn('BETA', codes)

    def test_operator_cannot_read_foreign_assignments(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get(f'/api/v1/admin/users/{self.user_b.id}/assignments/', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data
        if isinstance(payload, dict):
            payload = payload.get('results', payload.get('data', []))
        self.assertEqual(list(payload), [])

    def test_health_and_auth_remain_public(self):
        self.assertEqual(self.client.get('/api/health/').status_code, status.HTTP_200_OK)
        access = self.client.post(
            '/api/v1/public/access-requests/',
            {'website_url': 'http://spam.test'},
            format='json',
        )
        self.assertEqual(access.status_code, status.HTTP_201_CREATED)

    def test_my_sites_never_returns_foreign_sites(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get(reverse('sitesmgmt:my-sites'), **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        payload = response.data
        if isinstance(payload, dict):
            payload = payload.get('data', payload.get('results', payload))
        codes = [item['site']['code'] for item in payload]
        self.assertEqual(codes, ['A1'])
        self.assertNotIn('B1', codes)
        self.assertNotIn('A2', codes)

    def test_clients_are_tenant_scoped(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get('/api/v1/weighing/api/clients/', **headers)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        ids = self._list_ids(response)
        self.assertIn(self.client_a.id, ids)
        self.assertNotIn(self.client_b.id, ids)

    def test_schema_requires_authentication(self):
        response = self.client.get('/api/schema/', HTTP_HOST='testserver')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_operator_cannot_read_foreign_login_history(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.get(f'/api/v1/users/{self.user_b.id}/login-history/', **headers)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_operator_cannot_block_another_user(self):
        client, headers = self._auth(self.user_a, self.site_a1)
        response = client.post(f'/api/v1/users/{self.user_a_site2.id}/block/', **headers)
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
