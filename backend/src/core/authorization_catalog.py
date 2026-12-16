"""Catalogue unique des permissions et rôles système PESACORE."""

# Codes alignés sur frontend/src/types/permissions.ts (PERMISSIONS)
FRONTEND_PERMISSION_CODES = (
    'access.application',
    'user_management.view', 'user_management.create', 'user_management.edit',
    'user_management.delete', 'user_management.assign_roles',
    'system_config.view', 'system_config.edit', 'system_config.manage_sites',
    'system_config.manage_tenants',
    'settings.view', 'settings.edit',
    'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete',
    'weighing.cancel', 'weighing.complete',
    'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
    'quality_analysis.approve', 'quality_analysis.reject',
    'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
    'ticket_generation.email',
    'rejection.view', 'rejection.create', 'rejection.approve',
    'stock.view', 'stock.create', 'stock.edit', 'stock.delete',
    'stock.manage_movements', 'stock.manage_warehouses',
    'store.view', 'store.create',
    'permission_management.view', 'permission_management.create',
    'permission_management.edit', 'permission_management.delete',
    'permission_management.assign',
    'statistics.view', 'statistics.export', 'statistics.advanced',
    'export.excel', 'export.pdf', 'export.csv',
    'multi_site.view', 'multi_site.manage', 'multi_site.switch',
    'tenant_management.view', 'tenant_management.create', 'tenant_management.edit',
    'tenant_management.delete', 'tenant_management.block', 'tenant_management.unblock',
    'site_management.view', 'site_management.create', 'site_management.edit',
    'site_management.delete', 'site_management.switch',
    'user_tenant_management.view', 'user_tenant_management.create',
    'user_tenant_management.edit', 'user_tenant_management.delete',
    'user_tenant_management.assign_roles',
    'tenant_invitation.view', 'tenant_invitation.create',
    'tenant_invitation.accept', 'tenant_invitation.cancel',
    'audit.view', 'audit.logs', 'audit.reports',
)

# Codes réellement contrôlés par le backend et absents du catalogue frontend.
BACKEND_PERMISSION_CODES = (
    'weighing.read',
    'weighing.update',
    'weighing.approve',
    'weighing.reject',
    'quality.view',
    'quality.create',
    'quality.read',
    'quality.update',
    'quality.analyze',
    'quality.approve',
    'quality.reject',
    'ticket.read',
    'ticket.create',
    'ticket.update',
    'ticket.delete',
    'ticket.generate',
    'ticket.print',
    'stock.read',
    'stock.update',
    'stock.inventory',
    'stock.report',
    'product.read',
    'product.create',
    'product.update',
    'product.delete',
    'site.read',
    'site.create',
    'site.update',
    'site.delete',
    'site.block',
    'site.assign_users',
    'site.manage_roles',
    'site.user.create',
    'site.user.read',
    'site.user.update',
    'site.user.delete',
    'site.config.read',
    'site.config.update',
    'site.equipment.manage',
    'site.scale.manage',
    'tenant.read',
    'tenant.create',
    'tenant.update',
    'tenant.delete',
    'tenant.block',
    'tenant.activate',
    'tenant.user.create',
    'tenant.user.read',
    'tenant.user.update',
    'tenant.user.delete',
    'tenant.user.invite',
    'tenant.config.read',
    'tenant.config.update',
    'tenant.billing.read',
    'tenant.billing.update',
    'tenant.audit.read',
    'platform.user.create',
    'platform.user.read',
    'platform.user.update',
    'platform.user.delete',
    'platform.config.read',
    'platform.config.update',
    'platform.audit.read',
    'platform.monitoring.read',
    'platform.backup.manage',
    'platform.support.access',
    'platform.ticket.manage',
    'user.create',
    'user.update',
    'user.delete',
    'user.assign_roles',
    'admin.users',
    'admin.sites',
    'admin.tenants',
    'reports.generate',
)

PERMISSION_ALIASES = {
    'weighing.view': ('weighing.read',),
    'weighing.edit': ('weighing.update',),
    'weighing.complete': ('weighing.update',),
    'quality_analysis.view': ('quality.view', 'quality.read'),
    'quality_analysis.create': ('quality.create', 'quality.analyze'),
    'quality_analysis.edit': ('quality.update',),
    'quality_analysis.approve': ('quality.approve', 'weighing.approve'),
    'quality_analysis.reject': ('quality.reject', 'weighing.reject'),
    'ticket_generation.view': ('ticket.read',),
    'ticket_generation.create': ('ticket.create', 'ticket.generate'),
    'ticket_generation.print': ('ticket.print',),
    'stock.view': ('stock.read',),
    'stock.edit': ('stock.update',),
    'site_management.view': ('site.read',),
    'site_management.create': ('site.create',),
    'site_management.edit': ('site.update',),
    'site_management.delete': ('site.delete',),
    'tenant_management.view': ('tenant.read',),
    'tenant_management.create': ('tenant.create',),
    'tenant_management.edit': ('tenant.update',),
    'tenant_management.delete': ('tenant.delete',),
    'tenant_management.block': ('tenant.block',),
    'user_management.create': ('user.create',),
    'user_management.edit': ('user.update',),
    'user_management.delete': ('user.delete',),
    'user_management.assign_roles': ('user.assign_roles',),
    'statistics.view': ('reports.generate',),
}

SYSTEM_PERMISSION_CODES = tuple(
    dict.fromkeys([*FRONTEND_PERMISSION_CODES, *BACKEND_PERMISSION_CODES])
)

PLATFORM_ROLES = (
    'PLATFORM_SUPER_ADMIN',
    'PLATFORM_ADMIN',
    'PLATFORM_SUPPORT',
)
TENANT_ROLES = ('TENANT_OWNER', 'TENANT_ADMIN', 'TENANT_MANAGER')
SITE_ROLES = ('SITE_ADMIN', 'SITE_MANAGER', 'SITE_SUPERVISOR')
OPERATIONAL_ROLES = ('QUALITY_AGENT', 'STORE_MANAGER', 'OPERATOR', 'VIEWER')
STANDARD_ROLES = PLATFORM_ROLES + TENANT_ROLES + SITE_ROLES + OPERATIONAL_ROLES

HISTORICAL_ROLES = {
    'ADMINISTRATEUR': 'Administrateur historique — accès entreprise et site',
    'SUPERVISEUR': 'Superviseur historique — supervision des opérations de site',
    'OPERATEUR': 'Opérateur historique — opérations de pesée',
    'AGENT_QUALITE': 'Agent qualité historique',
    'STOCK': 'Gestionnaire de stock historique',
    'COMMERCIAL': 'Commercial historique',
    'FINANCE': 'Finance historique',
    'TECHNICIEN': 'Technicien historique',
    'AUDITEUR': 'Auditeur historique',
    'admin_system': 'Administrateur système historique',
    'superviseur': 'Superviseur historique (ancien code)',
    'operateur_pesee': 'Opérateur de pesée historique',
    'controleur_qualite': 'Contrôleur qualité historique',
    'stock': 'Stock historique (ancien code)',
    'commercial': 'Commercial historique (ancien code)',
    'finance': 'Finance historique (ancien code)',
    'technicien': 'Technicien historique (ancien code)',
    'auditeur': 'Auditeur historique (ancien code)',
}

ROLE_ALIASES = {
    'ADMINISTRATEUR': 'TENANT_OWNER',
    'admin_system': 'PLATFORM_ADMIN',
    'SUPERVISEUR': 'SITE_SUPERVISOR',
    'superviseur': 'SITE_SUPERVISOR',
    'OPERATEUR': 'OPERATOR',
    'operateur_pesee': 'OPERATOR',
    'SITE_OPERATOR': 'OPERATOR',
    'AGENT_QUALITE': 'QUALITY_AGENT',
    'controleur_qualite': 'QUALITY_AGENT',
    'STOCK': 'STORE_MANAGER',
    'stock': 'STORE_MANAGER',
}

ROLE_DEFINITIONS = {
    'PLATFORM_SUPER_ADMIN': {
        'display_name': 'Super Administrateur Plateforme',
        'description': 'Droits globaux de plateforme',
        'role_type': 'PLATFORM',
        'level': 0,
    },
    'PLATFORM_ADMIN': {
        'display_name': 'Administrateur Plateforme',
        'description': 'Gestion globale des tenants et de la configuration plateforme',
        'role_type': 'PLATFORM',
        'level': 1,
    },
    'PLATFORM_SUPPORT': {
        'display_name': 'Support Plateforme',
        'description': 'Support technique en lecture',
        'role_type': 'PLATFORM',
        'level': 2,
    },
    'TENANT_OWNER': {
        'display_name': 'Propriétaire Tenant',
        'description': 'Droits d’entreprise sur un tenant',
        'role_type': 'TENANT',
        'level': 3,
    },
    'TENANT_ADMIN': {
        'display_name': 'Administrateur Tenant',
        'description': 'Administration d’entreprise',
        'role_type': 'TENANT',
        'level': 4,
    },
    'TENANT_MANAGER': {
        'display_name': 'Gestionnaire Tenant',
        'description': 'Gestion opérationnelle d’entreprise',
        'role_type': 'TENANT',
        'level': 5,
    },
    'SITE_ADMIN': {
        'display_name': 'Administrateur Site',
        'description': 'Administration d’un site',
        'role_type': 'SITE',
        'level': 6,
    },
    'SITE_MANAGER': {
        'display_name': 'Gestionnaire Site',
        'description': 'Gestion d’un site',
        'role_type': 'SITE',
        'level': 7,
    },
    'SITE_SUPERVISOR': {
        'display_name': 'Superviseur Site',
        'description': 'Supervision des opérations d’un site',
        'role_type': 'SITE',
        'level': 8,
    },
    'QUALITY_AGENT': {
        'display_name': 'Agent Qualité',
        'description': 'Contrôle qualité et refoulement',
        'role_type': 'OPERATIONAL',
        'level': 9,
    },
    'STORE_MANAGER': {
        'display_name': 'Gestionnaire de Stock',
        'description': 'Gestion des stocks et magasins',
        'role_type': 'OPERATIONAL',
        'level': 9,
    },
    'OPERATOR': {
        'display_name': 'Opérateur',
        'description': 'Opérations de pesée',
        'role_type': 'OPERATIONAL',
        'level': 10,
    },
    'VIEWER': {
        'display_name': 'Consultant',
        'description': 'Consultation en lecture seule',
        'role_type': 'OPERATIONAL',
        'level': 11,
    },
}

_ALL = list(SYSTEM_PERMISSION_CODES)

ROLE_PERMISSIONS = {
    'PLATFORM_SUPER_ADMIN': [*FRONTEND_PERMISSION_CODES,
        'platform.user.create', 'platform.user.read', 'platform.user.update', 'platform.user.delete',
        'platform.config.read', 'platform.config.update', 'platform.audit.read',
        'platform.monitoring.read', 'platform.backup.manage', 'platform.support.access',
        'platform.ticket.manage', 'admin.users', 'admin.sites', 'admin.tenants',
    ],
    'PLATFORM_ADMIN': [
        'access.application',
        'tenant_management.view', 'tenant_management.create', 'tenant_management.edit',
        'tenant_management.block', 'tenant_management.unblock',
        'site_management.view', 'site_management.create', 'site_management.edit',
        'user_tenant_management.view', 'user_tenant_management.create',
        'user_tenant_management.edit', 'user_tenant_management.assign_roles',
        'tenant_invitation.view', 'tenant_invitation.create', 'tenant_invitation.cancel',
        'audit.view', 'audit.logs', 'statistics.view', 'statistics.export',
        'platform.user.read', 'platform.config.read', 'platform.config.update',
        'platform.audit.read', 'platform.monitoring.read',
        'admin.users', 'admin.sites', 'admin.tenants',
    ],
    'PLATFORM_SUPPORT': [
        'access.application',
        'tenant_management.view', 'site_management.view',
        'user_tenant_management.view', 'audit.view', 'statistics.view',
        'platform.user.read', 'platform.config.read', 'platform.audit.read',
        'platform.monitoring.read', 'platform.support.access',
    ],
    'TENANT_OWNER': [
        'access.application',
        'site_management.view', 'site_management.create', 'site_management.edit',
        'site_management.delete', 'site_management.switch',
        'user_tenant_management.view', 'user_tenant_management.create',
        'user_tenant_management.edit', 'user_tenant_management.delete',
        'user_tenant_management.assign_roles',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.delete',
        'weighing.cancel', 'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.delete',
        'stock.manage_movements', 'stock.manage_warehouses',
        'statistics.view', 'statistics.export', 'statistics.advanced',
        'export.excel', 'export.pdf', 'export.csv',
        'audit.view', 'audit.logs',
        'product.read', 'product.create', 'product.update', 'product.delete',
    ],
    'TENANT_ADMIN': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'user_tenant_management.view', 'user_tenant_management.create',
        'user_tenant_management.edit', 'user_tenant_management.assign_roles',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.manage_movements',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'audit.view',
        'product.read', 'product.create', 'product.update',
    ],
    'TENANT_MANAGER': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.manage_movements',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'product.read',
    ],
    'SITE_ADMIN': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'user_tenant_management.view',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.manage_movements',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'product.read', 'product.create', 'product.update',
        'site.assign_users', 'site.manage_roles',
    ],
    'SITE_MANAGER': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.manage_movements',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'product.read', 'product.create',
    ],
    'SITE_SUPERVISOR': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'ticket_generation.email',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'stock.view', 'stock.create', 'stock.edit', 'stock.manage_movements',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'product.read',
    ],
    'QUALITY_AGENT': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'quality_analysis.view', 'quality_analysis.create', 'quality_analysis.edit',
        'quality_analysis.approve', 'quality_analysis.reject',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'rejection.view', 'rejection.create', 'rejection.approve',
        'statistics.view',
        'product.read',
    ],
    'STORE_MANAGER': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'stock.view', 'stock.create', 'stock.edit', 'stock.delete',
        'stock.manage_movements', 'stock.manage_warehouses',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'product.read',
    ],
    'OPERATOR': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'weighing.view', 'weighing.create', 'weighing.edit', 'weighing.cancel',
        'weighing.complete',
        'ticket_generation.view', 'ticket_generation.create', 'ticket_generation.print',
        'rejection.view', 'rejection.create',
        'statistics.view',
        'product.read',
    ],
    'VIEWER': [
        'access.application',
        'site_management.view', 'site_management.switch',
        'weighing.view', 'quality_analysis.view', 'ticket_generation.view',
        'rejection.view', 'stock.view',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'audit.view', 'audit.logs', 'audit.reports',
        'product.read',
    ],
}

HISTORICAL_ROLE_PERMISSIONS = {
    'ADMINISTRATEUR': ROLE_PERMISSIONS['TENANT_OWNER'],
    'admin_system': ROLE_PERMISSIONS['PLATFORM_ADMIN'],
    'SUPERVISEUR': ROLE_PERMISSIONS['SITE_SUPERVISOR'],
    'superviseur': ROLE_PERMISSIONS['SITE_SUPERVISOR'],
    'OPERATEUR': ROLE_PERMISSIONS['OPERATOR'],
    'operateur_pesee': ROLE_PERMISSIONS['OPERATOR'],
    'AGENT_QUALITE': ROLE_PERMISSIONS['QUALITY_AGENT'],
    'controleur_qualite': ROLE_PERMISSIONS['QUALITY_AGENT'],
    'STOCK': ROLE_PERMISSIONS['STORE_MANAGER'],
    'stock': ROLE_PERMISSIONS['STORE_MANAGER'],
    'COMMERCIAL': [
        'access.application', 'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
    ],
    'commercial': [
        'access.application', 'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
    ],
    'FINANCE': [
        'access.application', 'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
    ],
    'finance': [
        'access.application', 'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
    ],
    'TECHNICIEN': [
        'access.application', 'system_config.view', 'system_config.edit', 'statistics.view',
    ],
    'technicien': [
        'access.application', 'system_config.view', 'system_config.edit', 'statistics.view',
    ],
    'AUDITEUR': [
        'access.application', 'weighing.view', 'quality_analysis.view',
        'ticket_generation.view', 'rejection.view', 'stock.view',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'multi_site.view', 'audit.view', 'audit.logs', 'audit.reports',
    ],
    'auditeur': [
        'access.application', 'weighing.view', 'quality_analysis.view',
        'ticket_generation.view', 'rejection.view', 'stock.view',
        'statistics.view', 'statistics.export',
        'export.excel', 'export.pdf', 'export.csv',
        'multi_site.view', 'audit.view', 'audit.logs', 'audit.reports',
    ],
}

PLATFORM_CONFIGURATION_DEFAULTS = {
    'platform.default_timezone': {
        'value': 'Africa/Abidjan',
        'description': 'Fuseau horaire par défaut de la plateforme',
    },
    'platform.default_locale': {
        'value': 'fr-CI',
        'description': 'Locale par défaut de la plateforme',
    },
    'platform.bootstrap_version': {
        'value': '1',
        'description': 'Version du catalogue d’initialisation production',
    },
}

UNIT_REFERENCES = (
    {'code': 'kg', 'label': 'Kilogrammes'},
    {'code': 'g', 'label': 'Grammes'},
    {'code': 't', 'label': 'Tonnes'},
    {'code': 'l', 'label': 'Litres'},
    {'code': 'ml', 'label': 'Millilitres'},
    {'code': 'pieces', 'label': 'Pièces'},
)

DOCUMENT_TYPE_REFERENCES = (
    {'code': 'LOT', 'label': 'Lot'},
    {'code': 'STEP', 'label': 'Étape'},
    {'code': 'TRANSFERT', 'label': 'Transfert'},
    {'code': 'DOSSIER', 'label': 'Dossier'},
    {'code': 'FACTURE', 'label': 'Facture'},
)

APPLICATION_MODULES = (
    {'code': 'weighing', 'label': 'Pesée'},
    {'code': 'quality', 'label': 'Qualité'},
    {'code': 'stock', 'label': 'Stock'},
    {'code': 'traceability', 'label': 'Traçabilité'},
    {'code': 'statistics', 'label': 'Statistiques'},
    {'code': 'administration', 'label': 'Administration'},
    {'code': 'platform', 'label': 'Plateforme'},
)


def infer_category(code: str) -> str:
    prefix = code.split('.')[0]
    mapping = {
        'access': 'ACCESS',
        'user_management': 'USER_MANAGEMENT',
        'user_tenant_management': 'USER_MANAGEMENT',
        'user': 'USER_MANAGEMENT',
        'system_config': 'SYSTEM_CONFIG',
        'settings': 'SYSTEM_CONFIG',
        'platform': 'SYSTEM_CONFIG',
        'weighing': 'WEIGHING',
        'product': 'WEIGHING',
        'quality_analysis': 'QUALITY_ANALYSIS',
        'quality': 'QUALITY_ANALYSIS',
        'ticket_generation': 'TICKET_GENERATION',
        'ticket': 'TICKET_GENERATION',
        'rejection': 'REJECTION',
        'stock': 'STOCK_MANAGEMENT',
        'store': 'STOCK_MANAGEMENT',
        'permission_management': 'ACCESS',
        'statistics': 'STATISTICS_REPORTS',
        'reports': 'STATISTICS_REPORTS',
        'export': 'EXPORT',
        'multi_site': 'MULTI_SITE',
        'tenant_management': 'MULTI_SITE',
        'tenant': 'MULTI_SITE',
        'site_management': 'MULTI_SITE',
        'site': 'MULTI_SITE',
        'tenant_invitation': 'USER_MANAGEMENT',
        'audit': 'AUDIT',
        'admin': 'SYSTEM_CONFIG',
    }
    return mapping.get(prefix, 'ACCESS')


def infer_access_level(code: str) -> str:
    if any(token in code for token in ('.delete', '.block', '.manage', '.assign', '.backup')):
        return 'admin'
    if any(token in code for token in (
        '.create', '.edit', '.update', '.complete', '.approve', '.export',
        '.print', '.email', '.cancel', '.analyze', '.invite',
    )):
        return 'write'
    return 'read'


def build_display_name(code: str) -> str:
    return code.replace('.', ' — ').replace('_', ' ').title()


def expand_permissions(codes):
    expanded = []
    for code in codes:
        if code not in expanded:
            expanded.append(code)
        for alias in PERMISSION_ALIASES.get(code, ()):
            if alias not in expanded:
                expanded.append(alias)
    return expanded


def permissions_for_role(role_name: str):
    if role_name in ROLE_PERMISSIONS:
        return expand_permissions(ROLE_PERMISSIONS[role_name])
    if role_name in HISTORICAL_ROLE_PERMISSIONS:
        return expand_permissions(HISTORICAL_ROLE_PERMISSIONS[role_name])
    return []


def django_group_name(role_name: str) -> str:
    return f'platform_{role_name.lower()}'


def role_name_from_django_group(group_name: str) -> str | None:
    if not group_name.startswith('platform_'):
        return None
    return group_name[len('platform_'):].upper()
