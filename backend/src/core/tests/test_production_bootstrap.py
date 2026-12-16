"""Tests d'initialisation de production PESACORE."""
from decimal import Decimal
from io import StringIO

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Permission, Role, RolePermission, UserRole
from accounts.permission_views import ALL_FRONTEND_PERMISSION_CODES
from core.authorization_catalog import (
    ROLE_PERMISSIONS,
    STANDARD_ROLES,
    SYSTEM_PERMISSION_CODES,
    permissions_for_role,
)
from core.production_bootstrap import ProductionBootstrap, assign_platform_admin
from notifications.models import NotificationTemplate
from platformmgmt.models import PlatformConfiguration, PlatformRole
from pont_bascule.models import PontBascule
from settings.models import PbSettings
from sitesmgmt.models import Site, Tenant, UserSiteAssignment
from weighing.models import Camion, Chauffeur, Client, Fournisseur, Pesee, Produit, TypeProduit

User = get_user_model()


def _counts():
    return {
        'permissions': Permission.objects.count(),
        'roles': Role.objects.count(),
        'platform_roles': PlatformRole.objects.count(),
        'role_permissions': RolePermission.objects.count(),
        'user_roles': UserRole.objects.count(),
        'tenants': Tenant.objects.count(),
        'sites': Site.objects.count(),
        'settings': PbSettings.objects.count(),
        'configs': PlatformConfiguration.objects.count(),
        'templates': NotificationTemplate.objects.count(),
        'users': User.objects.count(),
        'camions': Camion.objects.count(),
        'chauffeurs': Chauffeur.objects.count(),
        'fournisseurs': Fournisseur.objects.count(),
        'pesees': Pesee.objects.count(),
        'ponts': PontBascule.objects.count(),
    }


@pytest.mark.django_db
def test_bootstrap_on_empty_catalog_creates_system_data_only():
    report = ProductionBootstrap().run()
    assert not report.blocking
    assert Permission.objects.filter(name='weighing.complete').exists()
    assert set(STANDARD_ROLES).issubset(set(Role.objects.values_list('name', flat=True)))
    assert set(STANDARD_ROLES).issubset(set(PlatformRole.objects.values_list('name', flat=True)))
    assert PbSettings.objects.filter(setting_name='villes').exists()
    assert PbSettings.objects.filter(setting_name='motif_refoulee').exists()
    assert PbSettings.objects.filter(setting_name='unites_mesure').exists()
    assert PlatformConfiguration.objects.filter(key='platform.default_timezone').exists()
    assert NotificationTemplate.objects.count() >= 6
    assert Tenant.objects.count() == 0
    assert Site.objects.count() == 0
    assert Camion.objects.count() == 0
    assert Chauffeur.objects.count() == 0
    assert Fournisseur.objects.count() == 0
    assert Pesee.objects.count() == 0
    assert PontBascule.objects.count() == 0
    assert User.objects.count() == 0


@pytest.mark.django_db
def test_bootstrap_preserves_four_historical_roles_without_widening_them():
    historical = ['ADMINISTRATEUR', 'SUPERVISEUR', 'OPERATEUR', 'AGENT_QUALITE']
    for name in historical:
        Role.objects.create(name=name, description=f'Rôle historique {name}', is_active=True)

    user = User.objects.create_user(
        username='legacy.operator',
        email='legacy.operator@example.test',
        password='legacy-pass',
    )
    UserRole.objects.create(user=user, role=Role.objects.get(name='OPERATEUR'), is_active=True)

    report = ProductionBootstrap().run()
    assert not report.blocking
    for name in historical:
        role = Role.objects.get(name=name)
        assert role.is_active
        assert role.description == f'Rôle historique {name}'
        assert RolePermission.objects.filter(role=role).count() == 0
    assert UserRole.objects.filter(user=user, role__name='OPERATEUR', is_active=True).exists()
    assert UserRole.objects.filter(user=user).count() == 1


@pytest.mark.django_db
def test_second_bootstrap_run_creates_no_duplicates():
    first = ProductionBootstrap().run()
    assert not first.blocking
    before = _counts()
    second = ProductionBootstrap().run()
    assert not second.blocking
    assert _counts() == before
    assert second.created == []


@pytest.mark.django_db
def test_partial_initialization_can_resume():
    permissions_report = ProductionBootstrap(permissions_only=True).run()
    assert not permissions_report.blocking
    assert Permission.objects.count() == len(SYSTEM_PERMISSION_CODES)
    assert Role.objects.filter(name__in=STANDARD_ROLES).count() == 0
    assert PbSettings.objects.filter(setting_name='villes').count() == 0

    resumed = ProductionBootstrap().run()
    assert not resumed.blocking
    assert Role.objects.filter(name__in=STANDARD_ROLES).count() == len(STANDARD_ROLES)
    assert PbSettings.objects.filter(setting_name='villes').exists()
    check = ProductionBootstrap().run(check_only=True)
    assert check.missing == []
    assert not check.blocking


@pytest.mark.django_db
def test_custom_permission_metadata_and_links_are_preserved():
    Permission.objects.create(
        name='weighing.view',
        display_name='Libellé personnalisé',
        description='Description personnalisée',
        category='WEIGHING',
        default_access_level='admin',
        is_active=True,
    )
    Permission.objects.create(
        name='custom.audit.export',
        display_name='Export audit maison',
        description='Permission locale',
        category='AUDIT',
        default_access_level='read',
        is_active=True,
    )
    role = Role.objects.create(name='OPERATOR', description='Opérateur custom', is_active=True)
    permission = Permission.objects.get(name='weighing.view')
    RolePermission.objects.create(role=role, permission=permission, access_level='admin')

    report = ProductionBootstrap().run()
    assert not report.blocking
    permission.refresh_from_db()
    assert permission.display_name == 'Libellé personnalisé'
    assert permission.default_access_level == 'admin'
    assert Permission.objects.filter(name='custom.audit.export').exists()
    link = RolePermission.objects.get(role=role, permission=permission)
    assert link.access_level == 'admin'
    assert role.description == 'Opérateur custom'


@pytest.mark.django_db
def test_existing_superadmin_is_preserved_and_not_auto_assigned():
    admin = User.objects.create_superuser(
        username='root.admin',
        email='root.admin@example.test',
        password='keep-this-password',
    )
    password_hash = admin.password
    report = ProductionBootstrap().run()
    assert not report.blocking
    admin.refresh_from_db()
    assert admin.is_superuser
    assert admin.password == password_hash
    assert admin.check_password('keep-this-password')
    assert User.objects.filter(is_superuser=True).count() == 1
    assert not UserRole.objects.filter(user=admin).exists()
    assert not admin.groups.filter(name='platform_platform_super_admin').exists()


@pytest.mark.django_db
def test_assign_platform_admin_is_explicit_and_traceable():
    ProductionBootstrap().run()
    admin = User.objects.create_superuser(
        username='root.admin',
        email='root.admin@example.test',
        password='keep-this-password',
    )
    other = User.objects.create_user(
        username='plain.user',
        email='plain.user@example.test',
        password='plain-pass',
    )
    refused = assign_platform_admin('')
    assert refused.blocking
    refused_plain = assign_platform_admin(other.username)
    assert refused_plain.blocking
    assigned = assign_platform_admin(admin.username, actor=admin)
    assert not assigned.blocking
    assert UserRole.objects.filter(user=admin, role__name='PLATFORM_SUPER_ADMIN', is_active=True).exists()
    assert admin.groups.filter(name='platform_platform_super_admin').exists()


@pytest.mark.django_db
def test_dry_run_writes_nothing():
    before = _counts()
    report = ProductionBootstrap(dry_run=True).run()
    assert report.dry_run
    assert _counts() == before
    out = StringIO()
    call_command('bootstrap_production', '--dry-run', stdout=out)
    assert _counts() == before
    assert 'Mode dry-run: oui' in out.getvalue()


@pytest.mark.django_db
def test_check_fails_when_initialization_is_incomplete():
    with pytest.raises(CommandError):
        call_command('bootstrap_production', '--check')


@pytest.mark.django_db
def test_inactive_system_role_is_not_reactivated():
    Role.objects.create(name='VIEWER', description='Consultant', is_active=False)
    report = ProductionBootstrap().run()
    assert not report.blocking
    assert Role.objects.get(name='VIEWER').is_active is False
    assert RolePermission.objects.filter(role__name='VIEWER').count() == 0


@pytest.mark.django_db
def test_thirteen_profiles_match_standard_permission_matrix():
    ProductionBootstrap().run()
    client = APIClient()
    expected_denials = {
        'VIEWER': {'weighing.create', 'weighing.complete', 'stock.create'},
        'OPERATOR': {'quality_analysis.approve', 'stock.create', 'tenant_management.create'},
        'QUALITY_AGENT': {'weighing.create', 'stock.create'},
        'STORE_MANAGER': {'weighing.create', 'weighing.complete'},
        'PLATFORM_SUPPORT': {'weighing.create', 'tenant_management.create'},
        'TENANT_MANAGER': {'tenant_management.create', 'permission_management.assign'},
    }

    for role_name in STANDARD_ROLES:
        user = User.objects.create_user(
            username=f'profile.{role_name.lower()}',
            email=f'{role_name.lower()}@example.test',
            password='profile-pass',
        )
        UserRole.objects.create(user=user, role=Role.objects.get(name=role_name), is_active=True)
        client.force_authenticate(user=user)
        response = client.get('/api/v1/permissions/user-permissions/my_permissions/')
        assert response.status_code == 200, role_name
        codes = set(response.data['permission_codes'])
        for code in ROLE_PERMISSIONS[role_name]:
            assert code in codes, f'{role_name} missing {code}'
        for denied in expected_denials.get(role_name, set()):
            assert denied not in codes, f'{role_name} unexpectedly has {denied}'
        if role_name == 'OPERATOR':
            assert 'weighing.complete' in codes
        if role_name == 'PLATFORM_SUPER_ADMIN':
            assert set(ALL_FRONTEND_PERMISSION_CODES).issubset(codes)


@pytest.mark.django_db
def test_catalog_declares_runtime_and_frontend_permissions():
    assert 'weighing.complete' in SYSTEM_PERMISSION_CODES
    assert set(ALL_FRONTEND_PERMISSION_CODES).issubset(set(SYSTEM_PERMISSION_CODES))
    assert 'weighing.read' in permissions_for_role('OPERATOR')
    assert 'weighing.complete' in permissions_for_role('OPERATOR')


@pytest.mark.django_db
def test_bootstrap_then_tenant_and_site_isolation():
    ProductionBootstrap().run()
    role = Role.objects.get(name='OPERATOR')
    tenant_a = Tenant.objects.create(name='Tenant Alpha', code='ALPHA', is_active=True)
    tenant_b = Tenant.objects.create(name='Tenant Beta', code='BETA', is_active=True)
    site_a1 = Site.objects.create(tenant=tenant_a, name='Alpha Nord', code='A1', is_active=True)
    site_a2 = Site.objects.create(tenant=tenant_a, name='Alpha Sud', code='A2', is_active=True)
    site_b1 = Site.objects.create(tenant=tenant_b, name='Beta Unique', code='B1', is_active=True)

    user_a = User.objects.create_user(username='alpha.op', email='alpha.op@example.test', password='pass-alpha')
    user_a2 = User.objects.create_user(username='alpha.s2', email='alpha.s2@example.test', password='pass-alpha2')
    user_b = User.objects.create_user(username='beta.op', email='beta.op@example.test', password='pass-beta')
    UserSiteAssignment.objects.create(user=user_a, site=site_a1, role=role, is_active=True, is_default=True)
    UserSiteAssignment.objects.create(user=user_a2, site=site_a2, role=role, is_active=True, is_default=True)
    UserSiteAssignment.objects.create(user=user_b, site=site_b1, role=role, is_active=True, is_default=True)

    produit = Produit.objects.create(code='ISO-PROD', nom='Produit isolation', type=TypeProduit.ANACARDE)
    camion = Camion.objects.create(
        immatriculation='ISO123', marque='Test', modele='Iso', capacite=Decimal('10000.00'), proprietaire='Iso'
    )
    chauffeur = Chauffeur.objects.create(nom='Kone', prenom='Awa', permis='ISO-PERM', telephone='000')
    fournisseur = Fournisseur.objects.create(
        code_supplier='ISO-F', nom='Fournisseur Iso', cooperative='Coop', adresse='Adresse',
        contact='Contact', email='fournisseur.iso@example.test',
    )
    pont_a = PontBascule.objects.create(name='Pont Alpha', site=site_a1, tenant=tenant_a, status='active')
    pont_b = PontBascule.objects.create(name='Pont Beta', site=site_b1, tenant=tenant_b, status='active')
    pesee_a = Pesee.objects.create(
        reference='ISO-A-001', poids_brut=Decimal('1200.00'), camion=camion, chauffeur=chauffeur,
        produit=produit, fournisseur=fournisseur, pont_bascule=pont_a, agent=user_a,
        tenant=tenant_a, site=site_a1,
    )
    pesee_b = Pesee.objects.create(
        reference='ISO-B-001', poids_brut=Decimal('1300.00'), camion=camion, chauffeur=chauffeur,
        produit=produit, fournisseur=fournisseur, pont_bascule=pont_b, agent=user_b,
        tenant=tenant_b, site=site_b1,
    )
    Client.objects.create(code_client='ISO-CA', nom='Client Alpha', tenant=tenant_a, site=site_a1)
    Client.objects.create(code_client='ISO-CB', nom='Client Beta', tenant=tenant_b, site=site_b1)

    client = APIClient()
    client.force_authenticate(user=user_a)
    response = client.get(
        '/api/v1/weighing/api/pesees/',
        HTTP_X_SITE_ID=str(site_a1.id),
        HTTP_X_TENANT_ID=str(tenant_a.id),
    )
    assert response.status_code == 200
    payload = response.data.get('results', response.data.get('data', response.data))
    ids = {item['id'] for item in payload}
    assert pesee_a.id in ids
    assert pesee_b.id not in ids

    client.force_authenticate(user=user_a2)
    site_response = client.get(
        '/api/v1/weighing/api/pesees/',
        HTTP_X_SITE_ID=str(site_a2.id),
        HTTP_X_TENANT_ID=str(tenant_a.id),
    )
    assert site_response.status_code == 200
    site_payload = site_response.data.get('results', site_response.data.get('data', site_response.data))
    site_ids = {item['id'] for item in site_payload}
    assert pesee_a.id not in site_ids

    client.force_authenticate(user=user_b)
    forged = client.get(
        '/api/v1/weighing/api/pesees/',
        HTTP_X_SITE_ID=str(site_a1.id),
        HTTP_X_TENANT_ID=str(tenant_a.id),
    )
    assert forged.status_code == 200
    forged_payload = forged.data.get('results', forged.data.get('data', forged.data))
    forged_ids = {item['id'] for item in forged_payload}
    assert pesee_a.id not in forged_ids


@pytest.mark.django_db
def test_legacy_init_roles_does_not_delete_or_reactivate():
    Role.objects.create(name='VIEWER', description='désactivé volontairement', is_active=False)
    call_command('init_roles')
    assert Role.objects.filter(name='VIEWER', is_active=False).exists()
    assert Role.objects.filter(name='PLATFORM_SUPER_ADMIN').exists()
