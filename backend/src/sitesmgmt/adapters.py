"""
Adaptateur pour maintenir la compatibilité entre l'ancien modèle UserSite 
et le nouveau UserSiteAssignment de l'app administration.
"""
from django.db import models
from django.conf import settings

class UserSiteAdapter:
    """
    Adaptateur pour simuler l'ancien modèle UserSite en utilisant UserSiteAssignment
    """
    
    @staticmethod
    def get_user_sites(user):
        """Récupérer les sites assignés à un utilisateur"""
        from .models import UserSiteAssignment
        
        assignments = UserSiteAssignment.objects.filter(
            user=user,
            is_active=True
        ).select_related('site', 'role')
        
        # Convertir en format compatible avec l'ancien UserSite
        user_sites = []
        for assignment in assignments:
            user_site = type('UserSite', (), {
                'user': assignment.user,
                'site': assignment.site,
                'role_on_site': assignment.role.name,
                'is_active': assignment.is_active,
                'is_default': assignment.is_default,
                'assigned_at': assignment.created_at,
                'assigned_by': assignment.created_by,
                'id': assignment.id
            })()
            user_sites.append(user_site)
        
        return user_sites
    
    @staticmethod
    def get_user_site(user, site):
        """Récupérer une assignation spécifique utilisateur-site"""
        from .models import UserSiteAssignment
        
        try:
            assignment = UserSiteAssignment.objects.get(
                user=user,
                site=site,
                is_active=True
            )
            
            # Créer un objet compatible
            user_site = type('UserSite', (), {
                'user': assignment.user,
                'site': assignment.site,
                'role_on_site': assignment.role.name,
                'is_active': assignment.is_active,
                'is_default': assignment.is_default,
                'assigned_at': assignment.created_at,
                'assigned_by': assignment.created_by,
                'id': assignment.id
            })()
            
            return user_site
        except UserSiteAssignment.DoesNotExist:
            return None
    
    @staticmethod
    def create_user_site(user, site, role_name, assigned_by=None, is_default=False):
        """Créer une nouvelle assignation utilisateur-site"""
        from .models import UserSiteAssignment
        from accounts.models import Role
        
        # Trouver ou créer le rôle
        role, created = Role.objects.get_or_create(
            name=role_name,
            defaults={
                'description': f'Rôle créé via migration: {role_name}',
                'is_active': True,
                'permissions': []
            }
        )
        
        # Créer l'assignation
        assignment = UserSiteAssignment.objects.create(
            user=user,
            site=site,
            role=role,
            session_type='PERMANENTE',
            is_active=True,
            is_default=is_default,
            created_by=assigned_by
        )
        
        # Retourner un objet compatible
        user_site = type('UserSite', (), {
            'user': assignment.user,
            'site': assignment.site,
            'role_on_site': assignment.role.name,
            'is_active': assignment.is_active,
            'is_default': assignment.is_default,
            'assigned_at': assignment.created_at,
            'assigned_by': assignment.created_by,
            'id': assignment.id
        })()
        
        return user_site
    
    @staticmethod
    def update_user_site(user_site, **kwargs):
        """Mettre à jour une assignation existante"""
        from .models import UserSiteAssignment
        
        try:
            assignment = UserSiteAssignment.objects.get(id=user_site.id)
            
            if 'role_on_site' in kwargs:
                from accounts.models import Role
                role, created = Role.objects.get_or_create(
                    name=kwargs['role_on_site'],
                    defaults={
                        'description': f'Rôle créé via migration: {kwargs["role_on_site"]}',
                        'is_active': True,
                        'permissions': []
                    }
                )
                assignment.role = role
            
            if 'is_active' in kwargs:
                assignment.is_active = kwargs['is_active']
            
            if 'is_default' in kwargs:
                assignment.is_default = kwargs['is_default']
            
            assignment.save()
            
            # Mettre à jour l'objet compatible
            for key, value in kwargs.items():
                setattr(user_site, key, value)
            
            return user_site
            
        except UserSiteAssignment.DoesNotExist:
            return None
    
    @staticmethod
    def delete_user_site(user_site):
        """Supprimer une assignation (désactiver)"""
        from .models import UserSiteAssignment
        
        try:
            assignment = UserSiteAssignment.objects.get(id=user_site.id)
            assignment.is_active = False
            assignment.save()
            return True
        except UserSiteAssignment.DoesNotExist:
            return False
    
    @staticmethod
    def get_users_count(site):
        """Compter le nombre d'utilisateurs actifs sur un site"""
        from .models import UserSiteAssignment
        
        return UserSiteAssignment.objects.filter(
            site=site,
            is_active=True
        ).count()
    
    @staticmethod
    def get_or_create_user_site(user, site, defaults=None):
        """Récupérer ou créer une assignation utilisateur-site"""
        if defaults is None:
            defaults = {}
        
        existing = UserSiteAdapter.get_user_site(user, site)
        if existing:
            return existing, False
        
        role_name = defaults.get('role_on_site', 'OPERATEUR')
        assigned_by = defaults.get('assigned_by')
        is_default = defaults.get('is_default', False)
        
        new_user_site = UserSiteAdapter.create_user_site(
            user, site, role_name, assigned_by, is_default
        )
        
        return new_user_site, True
