"""Initialisation idempotente de production PESACORE."""
from __future__ import annotations

import json
from dataclasses import dataclass, field

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.db import transaction

from accounts.models import Permission, Role, RolePermission, UserRole
from core.authorization_catalog import (
    APPLICATION_MODULES,
    DOCUMENT_TYPE_REFERENCES,
    HISTORICAL_ROLES,
    PLATFORM_CONFIGURATION_DEFAULTS,
    ROLE_DEFINITIONS,
    STANDARD_ROLES,
    SYSTEM_PERMISSION_CODES,
    UNIT_REFERENCES,
    build_display_name,
    django_group_name,
    infer_access_level,
    infer_category,
    permissions_for_role,
)
from notifications.models import NotificationTemplate
from platformmgmt.models import PlatformAuditLog, PlatformConfiguration, PlatformRole
from settings.models import PbSettings
from sitesmgmt.models import Site, Tenant
from pont_bascule.models import PontBascule
from weighing.models import Camion, Chauffeur, Fournisseur, Pesee


User = get_user_model()

FORBIDDEN_DEMO_MARKERS = (
    'PESACORE',
    'Site Principal',
    'DEFAULT-001',
    'Produit Par Défaut',
    'Fournisseur Par Défaut',
    'CITA',
)


@dataclass
class BootstrapReport:
    created: list[str] = field(default_factory=list)
    preserved: list[str] = field(default_factory=list)
    conflicts: list[str] = field(default_factory=list)
    missing: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    dry_run: bool = False

    @property
    def blocking(self) -> bool:
        return bool(self.errors)

    def as_text(self) -> str:
        lines = [
            '=== Rapport bootstrap_production ===',
            f'Mode dry-run: {"oui" if self.dry_run else "non"}',
            f'Créés: {len(self.created)}',
            f'Préservés: {len(self.preserved)}',
            f'Conflits: {len(self.conflicts)}',
            f'Manquants: {len(self.missing)}',
            f'Avertissements: {len(self.warnings)}',
            f'Erreurs: {len(self.errors)}',
        ]
        for title, items in (
            ('Créés', self.created),
            ('Préservés', self.preserved),
            ('Conflits', self.conflicts),
            ('Manquants', self.missing),
            ('Avertissements', self.warnings),
            ('Erreurs', self.errors),
        ):
            if items:
                lines.append(f'-- {title} --')
                lines.extend(f'  - {item}' for item in items)
        return '\n'.join(lines)


def _load_notification_templates():
    from pathlib import Path
    fixture = Path(__file__).resolve().parent.parent / 'notifications' / 'fixtures' / 'notification_templates.json'
    return json.loads(fixture.read_text(encoding='utf-8'))


def _villes():
    from settings.management.commands.add_villes_cote_ivoire import get_villes_cote_ivoire
    return get_villes_cote_ivoire()


def _motifs():
    from settings.management.commands.add_refoulement_motifs import get_motifs_refoulement
    return get_motifs_refoulement()


class ProductionBootstrap:
    def __init__(self, *, dry_run=False, permissions_only=False, roles_only=False, references_only=False):
        self.dry_run = dry_run
        self.permissions_only = permissions_only
        self.roles_only = roles_only
        self.references_only = references_only
        self.report = BootstrapReport(dry_run=dry_run)

    def _do_permissions(self):
        return not self.roles_only and not self.references_only

    def _do_roles(self):
        return not self.permissions_only and not self.references_only

    def _do_references(self):
        return not self.permissions_only and not self.roles_only

    def run(self, *, check_only=False):
        if check_only:
            self._inspect()
            return self.report

        with transaction.atomic():
            if self._do_permissions():
                self._ensure_permissions()
            if self._do_roles():
                self._ensure_roles()
                self._ensure_role_permissions()
            if self._do_references():
                self._ensure_references()
            self._inspect()
            if self.dry_run:
                transaction.set_rollback(True)
        return self.report

    def _ensure_permissions(self):
        for code in SYSTEM_PERMISSION_CODES:
            permission = Permission.objects.filter(name=code).first()
            if permission is None:
                Permission.objects.create(
                    name=code,
                    display_name=build_display_name(code),
                    description=f'Permission système {code}',
                    category=infer_category(code),
                    default_access_level=infer_access_level(code),
                    is_active=True,
                )
                self.report.created.append(f'permission:{code}')
                continue
            self.report.preserved.append(f'permission:{code}')
            if not permission.is_active:
                self.report.warnings.append(f'permission désactivée volontairement: {code}')

    def _ensure_roles(self):
        for role_name in STANDARD_ROLES:
            definition = ROLE_DEFINITIONS[role_name]
            role = Role.objects.filter(name=role_name).first()
            if role is None:
                Role.objects.create(
                    name=role_name,
                    description=definition['description'],
                    is_active=True,
                )
                self.report.created.append(f'role:{role_name}')
            else:
                self.report.preserved.append(f'role:{role_name}')
                if not role.is_active:
                    self.report.warnings.append(f'rôle désactivé volontairement: {role_name}')
                elif role.description and role.description != definition['description']:
                    self.report.conflicts.append(
                        f'rôle {role_name}: description personnalisée conservée'
                    )

            platform_role = PlatformRole.objects.filter(name=role_name).first()
            if platform_role is None:
                PlatformRole.objects.create(
                    name=role_name,
                    display_name=definition['display_name'],
                    description=definition['description'],
                    role_type=definition['role_type'],
                    level=definition['level'],
                    is_system_role=True,
                    is_active=True,
                )
                self.report.created.append(f'platform_role:{role_name}')
            else:
                self.report.preserved.append(f'platform_role:{role_name}')
                if not platform_role.is_active:
                    self.report.warnings.append(
                        f'PlatformRole désactivé volontairement: {role_name}'
                    )

            group_name = django_group_name(role_name)
            _, created = Group.objects.get_or_create(name=group_name)
            if created:
                self.report.created.append(f'group:{group_name}')
            else:
                self.report.preserved.append(f'group:{group_name}')

        for role_name, description in HISTORICAL_ROLES.items():
            role = Role.objects.filter(name=role_name).first()
            if role is None:
                continue
            self.report.preserved.append(f'historical_role:{role_name}')
            if not role.is_active:
                self.report.warnings.append(f'rôle historique désactivé conservé: {role_name}')
            elif role.description and role.description != description:
                self.report.conflicts.append(
                    f'rôle historique {role_name}: description personnalisée conservée'
                )

    def _ensure_role_permissions(self):
        # LOT 4: affecter uniquement les rôles système identifiés.
        # Les rôles historiques restent intacts pour ne pas élargir
        # les droits des utilisateurs déjà affectés.
        role_names = list(STANDARD_ROLES)
        for role_name in role_names:
            role = Role.objects.filter(name=role_name).first()
            if role is None:
                self.report.missing.append(f'role:{role_name}')
                continue
            if not role.is_active:
                self.report.preserved.append(f'role_permissions_skipped_inactive:{role_name}')
                continue
            for code in permissions_for_role(role_name):
                permission = Permission.objects.filter(name=code).first()
                if permission is None:
                    self.report.missing.append(f'permission:{code}')
                    continue
                link = RolePermission.objects.filter(role=role, permission=permission).first()
                if link is None:
                    RolePermission.objects.create(
                        role=role,
                        permission=permission,
                        access_level=infer_access_level(code),
                    )
                    self.report.created.append(f'role_permission:{role_name}:{code}')
                else:
                    self.report.preserved.append(f'role_permission:{role_name}:{code}')

    def _ensure_setting(self, name, value):
        setting = PbSettings.objects.filter(setting_name=name).first()
        if setting is None:
            PbSettings.objects.create(
                setting_name=name,
                setting_value=json.dumps(value, ensure_ascii=False, indent=2),
                autoload=True,
            )
            self.report.created.append(f'setting:{name}')
        else:
            self.report.preserved.append(f'setting:{name}')

    def _ensure_references(self):
        self._ensure_setting('villes', _villes())
        self._ensure_setting('motif_refoulee', _motifs())
        self._ensure_setting('unites_mesure', list(UNIT_REFERENCES))
        self._ensure_setting('types_documents', list(DOCUMENT_TYPE_REFERENCES))
        self._ensure_setting('modules_applicatifs', list(APPLICATION_MODULES))

        for key, payload in PLATFORM_CONFIGURATION_DEFAULTS.items():
            config = PlatformConfiguration.objects.filter(key=key).first()
            if config is None:
                PlatformConfiguration.objects.create(
                    key=key,
                    value=payload['value'],
                    description=payload['description'],
                    is_active=True,
                )
                self.report.created.append(f'platform_configuration:{key}')
            else:
                self.report.preserved.append(f'platform_configuration:{key}')
                if config.value != payload['value']:
                    self.report.conflicts.append(
                        f'configuration {key}: valeur personnalisée conservée'
                    )

        for item in _load_notification_templates():
            fields = item['fields']
            template = NotificationTemplate.objects.filter(type=fields['type']).first()
            if template is None:
                NotificationTemplate.objects.create(
                    type=fields['type'],
                    title_template=fields['title_template'],
                    message_template=fields['message_template'],
                    is_active=fields.get('is_active', True),
                )
                self.report.created.append(f'notification_template:{fields["type"]}')
            else:
                self.report.preserved.append(f'notification_template:{fields["type"]}')
                if (
                    template.title_template != fields['title_template']
                    or template.message_template != fields['message_template']
                ):
                    self.report.conflicts.append(
                        f'template {fields["type"]}: contenu personnalisé conservé'
                    )

    def _inspect(self):
        if self._do_permissions() or not (self.roles_only or self.references_only):
            missing_permissions = [
                code for code in SYSTEM_PERMISSION_CODES
                if not Permission.objects.filter(name=code).exists()
            ]
            if missing_permissions:
                self.report.missing.extend(f'permission:{code}' for code in missing_permissions)
                if not self.dry_run:
                    self.report.errors.append(
                        f'{len(missing_permissions)} permission(s) système manquante(s)'
                    )

        if self._do_roles() or not (self.permissions_only or self.references_only):
            for role_name in STANDARD_ROLES:
                if not Role.objects.filter(name=role_name).exists():
                    self.report.missing.append(f'role:{role_name}')
                    if not self.dry_run:
                        self.report.errors.append(f'rôle système manquant: {role_name}')
                if not PlatformRole.objects.filter(name=role_name).exists():
                    self.report.missing.append(f'platform_role:{role_name}')
                    if not self.dry_run:
                        self.report.errors.append(f'PlatformRole manquant: {role_name}')

        if self._do_references() or not (self.permissions_only or self.roles_only):
            for setting_name in (
                'villes', 'motif_refoulee', 'unites_mesure',
                'types_documents', 'modules_applicatifs',
            ):
                if not PbSettings.objects.filter(setting_name=setting_name).exists():
                    self.report.missing.append(f'setting:{setting_name}')
                    if not self.dry_run:
                        self.report.errors.append(f'référentiel manquant: {setting_name}')

        demo_hits = []
        if Tenant.objects.filter(code='PESACORE').exists():
            demo_hits.append('tenant PESACORE')
        if Site.objects.filter(name='Site Principal').exists() or Site.objects.filter(code='ABJ').exists():
            demo_hits.append('site de démonstration')
        if Camion.objects.filter(immatriculation='DEFAULT-001').exists():
            demo_hits.append('camion DEFAULT-001')
        if Fournisseur.objects.filter(nom='Fournisseur Par Défaut').exists():
            demo_hits.append('fournisseur par défaut')
        if PontBascule.objects.filter(name='Pont Principal').exists() or PontBascule.objects.filter(code='PB-001').exists():
            demo_hits.append('pont-bascule de démonstration')
        if Chauffeur.objects.filter(nom='Chauffeur', prenom='Par Défaut').exists():
            demo_hits.append('chauffeur par défaut')
        if Pesee.objects.exists():
            demo_hits.append('opérations de pesée déjà présentes')
        if demo_hits:
            self.report.warnings.append(
                'données de démonstration déjà présentes (non créées par bootstrap): '
                + ', '.join(demo_hits)
            )

        superusers = list(User.objects.filter(is_superuser=True).values_list('username', flat=True))
        if superusers:
            self.report.preserved.append(
                'superadministrateur existant: ' + ', '.join(superusers)
            )
        else:
            self.report.warnings.append(
                'aucun superadministrateur Django détecté; bootstrap n’en crée pas'
            )


def assign_platform_admin(username: str, *, actor=None, dry_run=False):
    report = BootstrapReport(dry_run=dry_run)
    if not username:
        report.errors.append('username obligatoire')
        return report

    user = User.objects.filter(username=username).first()
    if user is None:
        report.errors.append(f'utilisateur introuvable: {username}')
        return report
    if not user.is_active:
        report.errors.append(f'compte inactif: {username}')
        return report
    if not (user.is_superuser or user.is_staff):
        report.errors.append(
            f'{username} n’est ni superuser ni staff; affectation refusée'
        )
        return report

    role_name = 'PLATFORM_SUPER_ADMIN' if user.is_superuser else 'PLATFORM_ADMIN'
    with transaction.atomic():
        role = Role.objects.filter(name=role_name).first()
        platform_role = PlatformRole.objects.filter(name=role_name, is_active=True).first()
        if role is None or platform_role is None:
            report.errors.append(
                f'rôle {role_name} absent; exécuter bootstrap_production avant assign_platform_admin'
            )
            return report

        group, _ = Group.objects.get_or_create(name=django_group_name(role_name))
        user_role = UserRole.objects.filter(user=user, role=role).first()
        if user_role is None:
            if not dry_run:
                UserRole.objects.create(user=user, role=role, assigned_by=actor, is_active=True)
            report.created.append(f'user_role:{username}:{role_name}')
        else:
            if not user_role.is_active:
                report.warnings.append(
                    f'UserRole désactivé volontairement conservé: {username}:{role_name}'
                )
            else:
                report.preserved.append(f'user_role:{username}:{role_name}')

        if group not in user.groups.all():
            if not dry_run:
                user.groups.add(group)
            report.created.append(f'group:{username}:{group.name}')
        else:
            report.preserved.append(f'group:{username}:{group.name}')

        if not dry_run:
            PlatformAuditLog.objects.create(
                user=actor or user,
                action='ASSIGN_PLATFORM_ADMIN',
                resource_type='user',
                resource_id=user.id,
                resource_name=user.username,
                details={'role': role_name, 'username': username},
            )
            report.created.append(f'audit:{username}:{role_name}')
        if dry_run:
            transaction.set_rollback(True)
    return report
