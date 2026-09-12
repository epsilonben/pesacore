"""
Commande Django pour initialiser les permissions et rôles.
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction
from weighing.models import Permission, Role, RolePermission
from weighing.permissions import ROLE_PERMISSIONS, Permissions

User = get_user_model()


class Command(BaseCommand):
    help = 'Initialise les permissions et rôles du système'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Supprime toutes les permissions et rôles existants avant de les recréer',
        )

    def handle(self, *args, **options):
        if options['reset']:
            self.stdout.write('Suppression des permissions et rôles existants...')
            RolePermission.objects.all().delete()
            Permission.objects.all().delete()
            Role.objects.all().delete()

        with transaction.atomic():
            # Créer les permissions
            self.create_permissions()
            
            # Créer les rôles
            self.create_roles()
            
            # Assigner les permissions aux rôles
            self.assign_permissions_to_roles()

        self.stdout.write(
            self.style.SUCCESS('Permissions et rôles initialisés avec succès!')
        )

    def create_permissions(self):
        """Crée toutes les permissions définies."""
        self.stdout.write('Création des permissions...')
        
        # Définir toutes les permissions avec leurs catégories
        permissions_data = [
            # Accès général
            (Permissions.ACCESS_APPLICATION, 'Accès à l\'application', 'ACCESS'),
            
            # Gestion des utilisateurs
            (Permissions.USER_MANAGEMENT_VIEW, 'Voir la gestion des utilisateurs', 'USER_MANAGEMENT'),
            (Permissions.USER_MANAGEMENT_CREATE, 'Créer des utilisateurs', 'USER_MANAGEMENT'),
            (Permissions.USER_MANAGEMENT_EDIT, 'Modifier des utilisateurs', 'USER_MANAGEMENT'),
            (Permissions.USER_MANAGEMENT_DELETE, 'Supprimer des utilisateurs', 'USER_MANAGEMENT'),
            (Permissions.USER_MANAGEMENT_ASSIGN_ROLES, 'Assigner des rôles', 'USER_MANAGEMENT'),
            
            # Configuration système
            (Permissions.SYSTEM_CONFIG_VIEW, 'Voir la configuration système', 'SYSTEM_CONFIG'),
            (Permissions.SYSTEM_CONFIG_EDIT, 'Modifier la configuration système', 'SYSTEM_CONFIG'),
            (Permissions.SYSTEM_CONFIG_MANAGE_SITES, 'Gérer les sites', 'SYSTEM_CONFIG'),
            (Permissions.SYSTEM_CONFIG_MANAGE_TENANTS, 'Gérer les tenants', 'SYSTEM_CONFIG'),
            
            # Pesée
            (Permissions.WEIGHING_VIEW, 'Voir les pesées', 'WEIGHING'),
            (Permissions.WEIGHING_CREATE, 'Créer des pesées', 'WEIGHING'),
            (Permissions.WEIGHING_EDIT, 'Modifier des pesées', 'WEIGHING'),
            (Permissions.WEIGHING_DELETE, 'Supprimer des pesées', 'WEIGHING'),
            (Permissions.WEIGHING_CANCEL, 'Annuler des pesées', 'WEIGHING_CANCELLATION'),
            (Permissions.WEIGHING_COMPLETE, 'Compléter des pesées', 'WEIGHING'),
            
            # Analyse qualité
            (Permissions.QUALITY_ANALYSIS_VIEW, 'Voir les analyses qualité', 'QUALITY_ANALYSIS'),
            (Permissions.QUALITY_ANALYSIS_CREATE, 'Créer des analyses qualité', 'QUALITY_ANALYSIS'),
            (Permissions.QUALITY_ANALYSIS_EDIT, 'Modifier des analyses qualité', 'QUALITY_ANALYSIS'),
            (Permissions.QUALITY_ANALYSIS_APPROVE, 'Approuver des analyses qualité', 'QUALITY_ANALYSIS'),
            (Permissions.QUALITY_ANALYSIS_REJECT, 'Rejeter des analyses qualité', 'QUALITY_ANALYSIS'),
            
            # Génération de tickets
            (Permissions.TICKET_GENERATION_VIEW, 'Voir la génération de tickets', 'TICKET_GENERATION'),
            (Permissions.TICKET_GENERATION_CREATE, 'Créer des tickets', 'TICKET_GENERATION'),
            (Permissions.TICKET_GENERATION_PRINT, 'Imprimer des tickets', 'TICKET_GENERATION'),
            (Permissions.TICKET_GENERATION_EMAIL, 'Envoyer des tickets par email', 'TICKET_GENERATION'),
            
            # Refoulement
            (Permissions.REJECTION_VIEW, 'Voir les refoulements', 'REJECTION'),
            (Permissions.REJECTION_CREATE, 'Créer des refoulements', 'REJECTION'),
            (Permissions.REJECTION_APPROVE, 'Approuver des refoulements', 'REJECTION'),
            
            # Gestion du stock
            (Permissions.STOCK_VIEW, 'Voir le stock', 'STOCK_MANAGEMENT'),
            (Permissions.STOCK_CREATE, 'Créer des entrées de stock', 'STOCK_MANAGEMENT'),
            (Permissions.STOCK_EDIT, 'Modifier le stock', 'STOCK_MANAGEMENT'),
            (Permissions.STOCK_DELETE, 'Supprimer des entrées de stock', 'STOCK_MANAGEMENT'),
            (Permissions.STOCK_MANAGE_MOVEMENTS, 'Gérer les mouvements de stock', 'STOCK_MANAGEMENT'),
            (Permissions.STOCK_MANAGE_WAREHOUSES, 'Gérer les entrepôts', 'STOCK_MANAGEMENT'),
            
            # Statistiques et rapports
            (Permissions.STATISTICS_VIEW, 'Voir les statistiques', 'STATISTICS_REPORTS'),
            (Permissions.STATISTICS_EXPORT, 'Exporter les statistiques', 'STATISTICS_REPORTS'),
            (Permissions.STATISTICS_ADVANCED, 'Accès aux statistiques avancées', 'STATISTICS_REPORTS'),
            
            # Export
            (Permissions.EXPORT_EXCEL, 'Exporter en Excel', 'EXPORT'),
            (Permissions.EXPORT_PDF, 'Exporter en PDF', 'EXPORT'),
            (Permissions.EXPORT_CSV, 'Exporter en CSV', 'EXPORT'),
            
            # Gestion multi-sites
            (Permissions.MULTI_SITE_VIEW, 'Voir les sites multiples', 'MULTI_SITE'),
            (Permissions.MULTI_SITE_MANAGE, 'Gérer les sites multiples', 'MULTI_SITE'),
            (Permissions.MULTI_SITE_SWITCH, 'Changer de site', 'MULTI_SITE'),
            
            # Audit
            (Permissions.AUDIT_VIEW, 'Voir les audits', 'AUDIT'),
            (Permissions.AUDIT_LOGS, 'Voir les logs d\'audit', 'AUDIT'),
            (Permissions.AUDIT_REPORTS, 'Générer des rapports d\'audit', 'AUDIT'),
        ]
        
        created_count = 0
        for code, name, category in permissions_data:
            permission, created = Permission.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'category': category,
                    'description': f'Permission pour {name.lower()}',
                    'access_level': 'WRITE' if 'CREATE' in code or 'EDIT' in code or 'DELETE' in code else 'READ'
                }
            )
            if created:
                created_count += 1
        
        self.stdout.write(f'  {created_count} permissions créées')

    def create_roles(self):
        """Crée tous les rôles définis."""
        self.stdout.write('Création des rôles...')
        
        created_count = 0
        for role_key, role_data in ROLE_PERMISSIONS.items():
            role, created = Role.objects.get_or_create(
                name=role_key,
                defaults={
                    'display_name': role_data['name'],
                    'description': role_data['description'],
                    'is_system_role': True
                }
            )
            if created:
                created_count += 1
        
        self.stdout.write(f'  {created_count} rôles créés')

    def assign_permissions_to_roles(self):
        """Assigne les permissions aux rôles."""
        self.stdout.write('Assignation des permissions aux rôles...')
        
        # Récupérer l'utilisateur admin système s'il existe
        admin_user = User.objects.filter(is_superuser=True).first()
        
        for role_key, role_data in ROLE_PERMISSIONS.items():
            try:
                role = Role.objects.get(name=role_key)
                permission_codes = role_data['permissions']
                
                # Si c'est l'admin système, lui donner toutes les permissions
                if role_key == 'admin_system':
                    permission_codes = [p[0] for p in [
                        (Permissions.ACCESS_APPLICATION, 'Accès à l\'application', 'ACCESS'),
                        (Permissions.USER_MANAGEMENT_VIEW, 'Voir la gestion des utilisateurs', 'USER_MANAGEMENT'),
                        (Permissions.USER_MANAGEMENT_CREATE, 'Créer des utilisateurs', 'USER_MANAGEMENT'),
                        (Permissions.USER_MANAGEMENT_EDIT, 'Modifier des utilisateurs', 'USER_MANAGEMENT'),
                        (Permissions.USER_MANAGEMENT_DELETE, 'Supprimer des utilisateurs', 'USER_MANAGEMENT'),
                        (Permissions.USER_MANAGEMENT_ASSIGN_ROLES, 'Assigner des rôles', 'USER_MANAGEMENT'),
                        (Permissions.SYSTEM_CONFIG_VIEW, 'Voir la configuration système', 'SYSTEM_CONFIG'),
                        (Permissions.SYSTEM_CONFIG_EDIT, 'Modifier la configuration système', 'SYSTEM_CONFIG'),
                        (Permissions.SYSTEM_CONFIG_MANAGE_SITES, 'Gérer les sites', 'SYSTEM_CONFIG'),
                        (Permissions.SYSTEM_CONFIG_MANAGE_TENANTS, 'Gérer les tenants', 'SYSTEM_CONFIG'),
                        (Permissions.WEIGHING_VIEW, 'Voir les pesées', 'WEIGHING'),
                        (Permissions.WEIGHING_CREATE, 'Créer des pesées', 'WEIGHING'),
                        (Permissions.WEIGHING_EDIT, 'Modifier des pesées', 'WEIGHING'),
                        (Permissions.WEIGHING_DELETE, 'Supprimer des pesées', 'WEIGHING'),
                        (Permissions.WEIGHING_CANCEL, 'Annuler des pesées', 'WEIGHING_CANCELLATION'),
                        (Permissions.WEIGHING_COMPLETE, 'Compléter des pesées', 'WEIGHING'),
                        (Permissions.QUALITY_ANALYSIS_VIEW, 'Voir les analyses qualité', 'QUALITY_ANALYSIS'),
                        (Permissions.QUALITY_ANALYSIS_CREATE, 'Créer des analyses qualité', 'QUALITY_ANALYSIS'),
                        (Permissions.QUALITY_ANALYSIS_EDIT, 'Modifier des analyses qualité', 'QUALITY_ANALYSIS'),
                        (Permissions.QUALITY_ANALYSIS_APPROVE, 'Approuver des analyses qualité', 'QUALITY_ANALYSIS'),
                        (Permissions.QUALITY_ANALYSIS_REJECT, 'Rejeter des analyses qualité', 'QUALITY_ANALYSIS'),
                        (Permissions.TICKET_GENERATION_VIEW, 'Voir la génération de tickets', 'TICKET_GENERATION'),
                        (Permissions.TICKET_GENERATION_CREATE, 'Créer des tickets', 'TICKET_GENERATION'),
                        (Permissions.TICKET_GENERATION_PRINT, 'Imprimer des tickets', 'TICKET_GENERATION'),
                        (Permissions.TICKET_GENERATION_EMAIL, 'Envoyer des tickets par email', 'TICKET_GENERATION'),
                        (Permissions.REJECTION_VIEW, 'Voir les refoulements', 'REJECTION'),
                        (Permissions.REJECTION_CREATE, 'Créer des refoulements', 'REJECTION'),
                        (Permissions.REJECTION_APPROVE, 'Approuver des refoulements', 'REJECTION'),
                        (Permissions.STOCK_VIEW, 'Voir le stock', 'STOCK_MANAGEMENT'),
                        (Permissions.STOCK_CREATE, 'Créer des entrées de stock', 'STOCK_MANAGEMENT'),
                        (Permissions.STOCK_EDIT, 'Modifier le stock', 'STOCK_MANAGEMENT'),
                        (Permissions.STOCK_DELETE, 'Supprimer des entrées de stock', 'STOCK_MANAGEMENT'),
                        (Permissions.STOCK_MANAGE_MOVEMENTS, 'Gérer les mouvements de stock', 'STOCK_MANAGEMENT'),
                        (Permissions.STOCK_MANAGE_WAREHOUSES, 'Gérer les entrepôts', 'STOCK_MANAGEMENT'),
                        (Permissions.STATISTICS_VIEW, 'Voir les statistiques', 'STATISTICS_REPORTS'),
                        (Permissions.STATISTICS_EXPORT, 'Exporter les statistiques', 'STATISTICS_REPORTS'),
                        (Permissions.STATISTICS_ADVANCED, 'Accès aux statistiques avancées', 'STATISTICS_REPORTS'),
                        (Permissions.EXPORT_EXCEL, 'Exporter en Excel', 'EXPORT'),
                        (Permissions.EXPORT_PDF, 'Exporter en PDF', 'EXPORT'),
                        (Permissions.EXPORT_CSV, 'Exporter en CSV', 'EXPORT'),
                        (Permissions.MULTI_SITE_VIEW, 'Voir les sites multiples', 'MULTI_SITE'),
                        (Permissions.MULTI_SITE_MANAGE, 'Gérer les sites multiples', 'MULTI_SITE'),
                        (Permissions.MULTI_SITE_SWITCH, 'Changer de site', 'MULTI_SITE'),
                        (Permissions.AUDIT_VIEW, 'Voir les audits', 'AUDIT'),
                        (Permissions.AUDIT_LOGS, 'Voir les logs d\'audit', 'AUDIT'),
                        (Permissions.AUDIT_REPORTS, 'Générer des rapports d\'audit', 'AUDIT'),
                    ]]
                
                assigned_count = 0
                for permission_code in permission_codes:
                    try:
                        permission = Permission.objects.get(code=permission_code)
                        role_permission, created = RolePermission.objects.get_or_create(
                            role=role,
                            permission=permission,
                            defaults={
                                'access_level': 'WRITE' if 'CREATE' in permission_code or 'EDIT' in permission_code or 'DELETE' in permission_code else 'READ',
                                'granted_by': admin_user
                            }
                        )
                        if created:
                            assigned_count += 1
                    except Permission.DoesNotExist:
                        self.stdout.write(
                            self.style.WARNING(f'  Permission {permission_code} non trouvée pour le rôle {role_key}')
                        )
                
                self.stdout.write(f'  {assigned_count} permissions assignées au rôle {role.display_name}')
                
            except Role.DoesNotExist:
                self.stdout.write(
                    self.style.ERROR(f'Rôle {role_key} non trouvé')
                )
