"""
Définition des permissions détaillées pour tous les rôles de la plateforme.
"""
from weighing.models import Permission, Role, RolePermission


# Permissions de gestion de plateforme
PLATFORM_PERMISSIONS = [
    # Gestion des tenants
    ('tenant.create', 'Créer des tenants', 'TENANT_MANAGEMENT'),
    ('tenant.read', 'Lire les tenants', 'TENANT_MANAGEMENT'),
    ('tenant.update', 'Modifier les tenants', 'TENANT_MANAGEMENT'),
    ('tenant.delete', 'Supprimer les tenants', 'TENANT_MANAGEMENT'),
    ('tenant.block', 'Bloquer des tenants', 'TENANT_MANAGEMENT'),
    ('tenant.activate', 'Activer des tenants', 'TENANT_MANAGEMENT'),
    
    # Gestion des utilisateurs plateforme
    ('platform.user.create', 'Créer des utilisateurs plateforme', 'USER_MANAGEMENT'),
    ('platform.user.read', 'Lire les utilisateurs plateforme', 'USER_MANAGEMENT'),
    ('platform.user.update', 'Modifier les utilisateurs plateforme', 'USER_MANAGEMENT'),
    ('platform.user.delete', 'Supprimer les utilisateurs plateforme', 'USER_MANAGEMENT'),
    
    # Configuration plateforme
    ('platform.config.read', 'Lire la configuration plateforme', 'SYSTEM_CONFIG'),
    ('platform.config.update', 'Modifier la configuration plateforme', 'SYSTEM_CONFIG'),
    
    # Audit et monitoring
    ('platform.audit.read', 'Accès aux logs d\'audit', 'AUDIT'),
    ('platform.monitoring.read', 'Accès au monitoring', 'AUDIT'),
    ('platform.backup.manage', 'Gestion des sauvegardes', 'SYSTEM_CONFIG'),
    
    # Support
    ('platform.support.access', 'Accès au support', 'USER_MANAGEMENT'),
    ('platform.ticket.manage', 'Gestion des tickets de support', 'USER_MANAGEMENT'),
]


# Permissions de gestion de tenant
TENANT_PERMISSIONS = [
    # Gestion des sites
    ('site.create', 'Créer des sites', 'MULTI_SITE'),
    ('site.read', 'Lire les sites', 'MULTI_SITE'),
    ('site.update', 'Modifier les sites', 'MULTI_SITE'),
    ('site.delete', 'Supprimer les sites', 'MULTI_SITE'),
    ('site.block', 'Bloquer des sites', 'MULTI_SITE'),
    
    # Gestion des utilisateurs tenant
    ('tenant.user.create', 'Créer des utilisateurs tenant', 'USER_MANAGEMENT'),
    ('tenant.user.read', 'Lire les utilisateurs tenant', 'USER_MANAGEMENT'),
    ('tenant.user.update', 'Modifier les utilisateurs tenant', 'USER_MANAGEMENT'),
    ('tenant.user.delete', 'Supprimer les utilisateurs tenant', 'USER_MANAGEMENT'),
    ('tenant.user.invite', 'Inviter des utilisateurs', 'USER_MANAGEMENT'),
    
    # Configuration tenant
    ('tenant.config.read', 'Lire la configuration tenant', 'SYSTEM_CONFIG'),
    ('tenant.config.update', 'Modifier la configuration tenant', 'SYSTEM_CONFIG'),
    
    # Facturation
    ('tenant.billing.read', 'Lire la facturation', 'SYSTEM_CONFIG'),
    ('tenant.billing.update', 'Modifier la facturation', 'SYSTEM_CONFIG'),
    
    # Audit tenant
    ('tenant.audit.read', 'Accès aux logs d\'audit tenant', 'AUDIT'),
]


# Permissions de gestion de site
SITE_PERMISSIONS = [
    # Gestion des utilisateurs site
    ('site.user.create', 'Créer des utilisateurs site', 'USER_MANAGEMENT'),
    ('site.user.read', 'Lire les utilisateurs site', 'USER_MANAGEMENT'),
    ('site.user.update', 'Modifier les utilisateurs site', 'USER_MANAGEMENT'),
    ('site.user.delete', 'Supprimer les utilisateurs site', 'USER_MANAGEMENT'),
    
    # Configuration site
    ('site.config.read', 'Lire la configuration site', 'SYSTEM_CONFIG'),
    ('site.config.update', 'Modifier la configuration site', 'SYSTEM_CONFIG'),
    
    # Équipements
    ('site.equipment.manage', 'Gestion des équipements', 'SYSTEM_CONFIG'),
    ('site.scale.manage', 'Gestion des ponts bascules', 'SYSTEM_CONFIG'),
]


# Permissions opérationnelles (incluant STORE_MANAGER)
OPERATIONAL_PERMISSIONS = [
    # Pesée
    ('weighing.create', 'Créer des pesées', 'WEIGHING'),
    ('weighing.read', 'Lire les pesées', 'WEIGHING'),
    ('weighing.update', 'Modifier les pesées', 'WEIGHING'),
    ('weighing.delete', 'Supprimer les pesées', 'WEIGHING'),
    ('weighing.cancel', 'Annuler des pesées', 'WEIGHING_CANCELLATION'),
    
    # Analyse qualité
    ('quality.analyze', 'Effectuer des analyses qualité', 'QUALITY_ANALYSIS'),
    ('quality.read', 'Lire les analyses qualité', 'QUALITY_ANALYSIS'),
    ('quality.update', 'Modifier les analyses qualité', 'QUALITY_ANALYSIS'),
    
    # Refoulement
    ('rejection.create', 'Créer des refoulements', 'REJECTION'),
    ('rejection.read', 'Lire les refoulements', 'REJECTION'),
    ('rejection.update', 'Modifier les refoulements', 'REJECTION'),
    
    # Génération de tickets
    ('ticket.generate', 'Générer des tickets', 'TICKET_GENERATION'),
    ('ticket.read', 'Lire les tickets', 'TICKET_GENERATION'),
    ('ticket.print', 'Imprimer des tickets', 'TICKET_GENERATION'),
    
    # Gestion du stock (STORE_MANAGER)
    ('stock.read', 'Lire le stock', 'STOCK_MANAGEMENT'),
    ('stock.update', 'Modifier le stock', 'STOCK_MANAGEMENT'),
    ('stock.create', 'Créer des mouvements de stock', 'STOCK_MANAGEMENT'),
    ('stock.delete', 'Supprimer des mouvements de stock', 'STOCK_MANAGEMENT'),
    ('stock.inventory', 'Effectuer des inventaires', 'STOCK_MANAGEMENT'),
    ('stock.report', 'Générer des rapports de stock', 'STOCK_MANAGEMENT'),
    
    # Statistiques et rapports
    ('statistics.read', 'Lire les statistiques', 'STATISTICS_REPORTS'),
    ('reports.generate', 'Générer des rapports', 'STATISTICS_REPORTS'),
    
    # Export
    ('export.excel', 'Exporter en Excel', 'EXPORT'),
    ('export.pdf', 'Exporter en PDF', 'EXPORT'),
]


# Définition des rôles avec leurs permissions
ROLES_DEFINITION = {
    # Rôles de plateforme
    'PLATFORM_SUPER_ADMIN': {
        'display_name': 'Super Administrateur Plateforme',
        'description': 'Administrateur suprême de la plateforme avec tous les droits',
        'role_type': 'PLATFORM',
        'level': 0,
        'permissions': [perm[0] for perm in PLATFORM_PERMISSIONS + TENANT_PERMISSIONS + SITE_PERMISSIONS + OPERATIONAL_PERMISSIONS],
        'access_level': 'ADMIN'
    },
    
    'PLATFORM_ADMIN': {
        'display_name': 'Administrateur Plateforme',
        'description': 'Administrateur de la plateforme avec droits de gestion des tenants',
        'role_type': 'PLATFORM',
        'level': 1,
        'permissions': [perm[0] for perm in PLATFORM_PERMISSIONS + TENANT_PERMISSIONS],
        'access_level': 'ADMIN'
    },
    
    'PLATFORM_SUPPORT': {
        'display_name': 'Support Plateforme',
        'description': 'Support technique de la plateforme',
        'role_type': 'PLATFORM',
        'level': 2,
        'permissions': [
            'tenant.read', 'platform.user.read', 'platform.config.read',
            'platform.support.access', 'platform.ticket.manage'
        ],
        'access_level': 'READ'
    },
    
    # Rôles de tenant
    'TENANT_OWNER': {
        'display_name': 'Propriétaire Tenant',
        'description': 'Propriétaire du tenant avec tous les droits sur le tenant',
        'role_type': 'TENANT',
        'level': 0,
        'permissions': [perm[0] for perm in TENANT_PERMISSIONS + SITE_PERMISSIONS + OPERATIONAL_PERMISSIONS],
        'access_level': 'ADMIN'
    },
    
    'TENANT_ADMIN': {
        'display_name': 'Administrateur Tenant',
        'description': 'Administrateur du tenant avec droits de gestion des sites',
        'role_type': 'TENANT',
        'level': 1,
        'permissions': [perm[0] for perm in TENANT_PERMISSIONS + SITE_PERMISSIONS],
        'access_level': 'ADMIN'
    },
    
    'TENANT_MANAGER': {
        'display_name': 'Gestionnaire Tenant',
        'description': 'Gestionnaire du tenant avec droits limités',
        'role_type': 'TENANT',
        'level': 2,
        'permissions': [
            'site.read', 'site.update', 'tenant.user.read', 'tenant.user.create',
            'tenant.config.read', 'statistics.read', 'reports.generate'
        ],
        'access_level': 'WRITE'
    },
    
    # Rôles de site
    'SITE_ADMIN': {
        'display_name': 'Administrateur Site',
        'description': 'Administrateur du site avec tous les droits sur le site',
        'role_type': 'SITE',
        'level': 0,
        'permissions': [perm[0] for perm in SITE_PERMISSIONS + OPERATIONAL_PERMISSIONS],
        'access_level': 'ADMIN'
    },
    
    'SITE_MANAGER': {
        'display_name': 'Gestionnaire Site',
        'description': 'Gestionnaire du site avec droits de supervision',
        'role_type': 'SITE',
        'level': 1,
        'permissions': [
            'weighing.read', 'weighing.update', 'quality.read', 'quality.update',
            'rejection.read', 'rejection.update', 'ticket.read', 'ticket.generate',
            'stock.read', 'stock.update', 'statistics.read', 'reports.generate',
            'export.excel', 'export.pdf'
        ],
        'access_level': 'WRITE'
    },
    
    'SITE_SUPERVISOR': {
        'display_name': 'Superviseur Site',
        'description': 'Superviseur du site avec droits de supervision des opérations',
        'role_type': 'SITE',
        'level': 2,
        'permissions': [
            'weighing.read', 'weighing.update', 'quality.read', 'quality.update',
            'rejection.read', 'rejection.update', 'ticket.read', 'ticket.generate',
            'stock.read', 'statistics.read', 'reports.generate'
        ],
        'access_level': 'WRITE'
    },
    
    # Rôles opérationnels
    'QUALITY_AGENT': {
        'display_name': 'Agent Qualité',
        'description': 'Agent qualité avec droits d\'analyse et de refoulement',
        'role_type': 'OPERATIONAL',
        'level': 0,
        'permissions': [
            'weighing.read', 'quality.analyze', 'quality.read', 'quality.update',
            'rejection.create', 'rejection.read', 'rejection.update',
            'ticket.read', 'ticket.generate', 'export.pdf'
        ],
        'access_level': 'WRITE'
    },
    
    'STORE_MANAGER': {
        'display_name': 'Gestionnaire de Stock',
        'description': 'Gestionnaire de stock avec droits complets sur la gestion du stock',
        'role_type': 'OPERATIONAL',
        'level': 0,
        'permissions': [
            'stock.read', 'stock.update', 'stock.create', 'stock.delete',
            'stock.inventory', 'stock.report', 'weighing.read',
            'statistics.read', 'reports.generate', 'export.excel', 'export.pdf'
        ],
        'access_level': 'WRITE'
    },
    
    'OPERATOR': {
        'display_name': 'Opérateur',
        'description': 'Opérateur avec droits de base pour les pesées',
        'role_type': 'OPERATIONAL',
        'level': 1,
        'permissions': [
            'weighing.create', 'weighing.read', 'weighing.update', 'weighing.complete',
            'ticket.read', 'ticket.generate', 'ticket.print',
            'stock.read'
        ],
        'access_level': 'WRITE'
    },
    
    'VIEWER': {
        'display_name': 'Consultant',
        'description': 'Utilisateur en lecture seule',
        'role_type': 'OPERATIONAL',
        'level': 2,
        'permissions': [
            'weighing.read', 'quality.read', 'rejection.read',
            'ticket.read', 'stock.read', 'statistics.read',
            'reports.generate', 'export.excel', 'export.pdf'
        ],
        'access_level': 'READ'
    },
}


def create_permissions():
    """
    Créer toutes les permissions dans la base de données.
    """
    all_permissions = PLATFORM_PERMISSIONS + TENANT_PERMISSIONS + SITE_PERMISSIONS + OPERATIONAL_PERMISSIONS
    
    for perm_code, perm_name, category in all_permissions:
        permission, created = Permission.objects.get_or_create(
            code=perm_code,
            defaults={
                'name': perm_name,
                'category': category,
                'access_level': 'READ',
                'is_active': True
            }
        )
        if created:
            print(f"✅ Permission créée: {perm_code} - {perm_name}")


def create_platform_roles():
    """
    Créer tous les rôles de plateforme dans la base de données.
    """
    from platformmgmt.models import PlatformRole
    
    for role_name, role_data in ROLES_DEFINITION.items():
        platform_role, created = PlatformRole.objects.get_or_create(
            name=role_name,
            defaults={
                'display_name': role_data['display_name'],
                'description': role_data['description'],
                'role_type': role_data['role_type'],
                'level': role_data['level'],
                'is_system_role': True,
                'is_active': True
            }
        )
        
        if created:
            print(f"✅ Rôle créé: {role_name} - {role_data['display_name']}")
            
            # Créer le rôle Django correspondant
            django_role, created = Role.objects.get_or_create(
                name=role_name,
                defaults={
                    'display_name': role_data['display_name'],
                    'description': role_data['description'],
                    'is_system_role': True,
                    'is_active': True
                }
            )
            
            if created:
                print(f"✅ Rôle Django créé: {role_name}")
                
                # Assigner les permissions au rôle Django
                for perm_code in role_data['permissions']:
                    try:
                        permission = Permission.objects.get(code=perm_code)
                        role_permission, created = RolePermission.objects.get_or_create(
                            role=django_role,
                            permission=permission,
                            defaults={
                                'access_level': role_data['access_level']
                            }
                        )
                        if created:
                            print(f"  ✅ Permission assignée: {perm_code}")
                    except Permission.DoesNotExist:
                        print(f"  ❌ Permission non trouvée: {perm_code}")


def setup_platform_permissions():
    """
    Configuration complète des permissions de la plateforme.
    """
    print("🚀 Configuration des permissions de la plateforme...")
    
    # Créer les permissions
    create_permissions()
    
    # Créer les rôles
    create_platform_roles()
    
    print("✅ Configuration des permissions terminée!")


if __name__ == "__main__":
    setup_platform_permissions()
