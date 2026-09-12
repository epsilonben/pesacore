"""
Vues pour la gestion des permissions côté backend
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Q
from django.http import HttpResponse
import csv
import io

from accounts.models import UserRole
from accounts.models import Role, Permission, RolePermission
from weighing.permission_serializers import (
    PermissionSerializer, 
    RoleSerializer, 
    RolePermissionSerializer
)
from core.permissions import BaseRolePermission, has_permission


class PermissionManagementPermission(BaseRolePermission):
    """
    Permission personnalisée pour la gestion des permissions
    """
    
    def check_permission(self, request, view):
        """Vérifier les permissions selon l'action de la vue"""
        if not hasattr(view, 'get_permission_codes'):
            return False
        
        permission_codes = view.get_permission_codes()
        if not permission_codes:
            return True
        
        tenant_id = getattr(request, 'active_tenant', None)
        site_id = getattr(request, 'active_site', None)
        
        # Vérifier si l'utilisateur a au moins une des permissions requises
        return any(has_permission(request.user, code, tenant_id, site_id) for code in permission_codes)


class PermissionManagementViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des permissions
    """
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated, PermissionManagementPermission]
    
    def get_permission_codes(self):
        """Retourner les codes de permission requis selon l'action"""
        action_permissions = {
            'list': ['permission_management.view'],
            'retrieve': ['permission_management.view'],
            'create': ['permission_management.create'],
            'update': ['permission_management.edit'],
            'partial_update': ['permission_management.edit'],
            'destroy': ['permission_management.delete'],
        }
        return action_permissions.get(self.action, [])
    
    def get_queryset(self):
        """Filtrer les permissions selon les paramètres"""
        queryset = Permission.objects.all()
        
        # Filtres
        category = self.request.query_params.get('category')
        access_level = self.request.query_params.get('access_level')
        is_active = self.request.query_params.get('is_active')
        search = self.request.query_params.get('search')
        
        if category:
            queryset = queryset.filter(category=category)
        if access_level:
            queryset = queryset.filter(access_level=access_level)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(code__icontains=search)
            )
        
        return queryset.order_by('category', 'name')
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Récupérer les permissions groupées par catégorie"""
        permissions = self.get_queryset()
        categories = {}
        
        for permission in permissions:
            if permission.category not in categories:
                categories[permission.category] = []
            categories[permission.category].append(PermissionSerializer(permission).data)
        
        return Response(categories)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Récupérer toutes les catégories de permissions"""
        categories = Permission.objects.values_list('category', flat=True).distinct().order_by('category')
        return Response(list(categories))
    
    @action(detail=False, methods=['get'])
    def access_levels(self, request):
        """Récupérer tous les niveaux d'accès"""
        levels = Permission.objects.values_list('access_level', flat=True).distinct().order_by('access_level')
        return Response(list(levels))
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Rechercher des permissions"""
        query = request.query_params.get('q', '')
        if not query:
            return Response([])
        
        permissions = Permission.objects.filter(
            Q(name__icontains=query) | Q(code__icontains=query)
        )[:20]  # Limiter à 20 résultats
        
        serializer = self.get_serializer(permissions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def check_exists(self, request):
        """Vérifier si une permission existe"""
        code = request.query_params.get('code')
        if not code:
            return Response({'exists': False})
        
        exists = Permission.objects.filter(code=code).exists()
        return Response({'exists': exists})
    
    @action(detail=False, methods=['get'])
    def export(self, request):
        """Exporter les permissions en CSV"""
        permissions = self.get_queryset()
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="permissions.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Code', 'Nom', 'Description', 'Catégorie', 'Niveau d\'accès', 'Actif'])
        
        for permission in permissions:
            writer.writerow([
                permission.code,
                permission.name,
                permission.description,
                permission.category,
                permission.access_level,
                'Oui' if permission.is_active else 'Non'
            ])
        
        return response


class RoleManagementViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des rôles
    """
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated, PermissionManagementPermission]
    
    def get_permission_codes(self):
        """Retourner les codes de permission requis selon l'action"""
        action_permissions = {
            'list': ['permission_management.view'],
            'retrieve': ['permission_management.view'],
            'create': ['permission_management.create'],
            'update': ['permission_management.edit'],
            'partial_update': ['permission_management.edit'],
            'destroy': ['permission_management.delete'],
        }
        return action_permissions.get(self.action, [])
    
    def get_queryset(self):
        """Filtrer les rôles selon les paramètres"""
        queryset = Role.objects.annotate(
            permissions_count=Count('permissions', distinct=True),
            users_count=Count('users', distinct=True)
        )
        
        # Filtres
        is_active = self.request.query_params.get('is_active')
        is_system_role = self.request.query_params.get('is_system_role')
        search = self.request.query_params.get('search')
        
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        if is_system_role is not None:
            queryset = queryset.filter(is_system_role=is_system_role.lower() == 'true')
        if search:
            queryset = queryset.filter(
                Q(name__icontains=search) | Q(display_name__icontains=search)
            )
        
        return queryset.order_by('name')
    
    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        """Récupérer les permissions d'un rôle"""
        role = self.get_object()
        permissions = Permission.objects.filter(
            roles__role=role
        ).order_by('category', 'name')
        
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Rechercher des rôles"""
        query = request.query_params.get('q', '')
        if not query:
            return Response([])
        
        roles = Role.objects.filter(
            Q(name__icontains=query) | Q(display_name__icontains=query)
        )[:20]  # Limiter à 20 résultats
        
        serializer = self.get_serializer(roles, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def check_exists(self, request):
        """Vérifier si un rôle existe"""
        name = request.query_params.get('name')
        if not name:
            return Response({'exists': False})
        
        exists = Role.objects.filter(name=name).exists()
        return Response({'exists': exists})
    
    @action(detail=False, methods=['get'])
    def export(self, request):
        """Exporter les rôles en CSV"""
        roles = self.get_queryset()
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="roles.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Nom', 'Nom d\'affichage', 'Description', 'Rôle système', 'Actif', 'Permissions', 'Utilisateurs'])
        
        for role in roles:
            writer.writerow([
                role.name,
                role.display_name,
                role.description,
                'Oui' if role.is_system_role else 'Non',
                'Oui' if role.is_active else 'Non',
                role.permissions_count,
                role.users_count
            ])
        
        return response


class RolePermissionManagementViewSet(viewsets.ModelViewSet):
    """
    ViewSet pour la gestion des associations rôle-permission
    """
    queryset = RolePermission.objects.all()
    serializer_class = RolePermissionSerializer
    permission_classes = [IsAuthenticated, PermissionManagementPermission]
    
    def get_permission_codes(self):
        """Retourner les codes de permission requis selon l'action"""
        return ['permission_management.assign']
    
    def create(self, request, *args, **kwargs):
        """Associer une permission à un rôle"""
        role_id = request.data.get('role_id')
        permission_id = request.data.get('permission_id')
        access_level = request.data.get('access_level', 'READ')
        
        if not role_id or not permission_id:
            return Response(
                {'error': 'role_id et permission_id sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            role = Role.objects.get(id=role_id)
            permission = Permission.objects.get(id=permission_id)
        except (Role.DoesNotExist, Permission.DoesNotExist):
            return Response(
                {'error': 'Rôle ou permission introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Vérifier si l'association existe déjà
        if RolePermission.objects.filter(role=role, permission=permission).exists():
            return Response(
                {'error': 'Cette permission est déjà associée à ce rôle'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Créer l'association
        role_permission = RolePermission.objects.create(
            role=role,
            permission=permission,
            access_level=access_level,
            granted_by=request.user
        )
        
        serializer = self.get_serializer(role_permission)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    
    def destroy(self, request, *args, **kwargs):
        """Retirer une permission d'un rôle"""
        # Pour DELETE, on utilise les paramètres de requête
        role_id = request.query_params.get('role_id')
        permission_id = request.query_params.get('permission_id')
        
        if not role_id or not permission_id:
            return Response(
                {'error': 'role_id et permission_id sont requis'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            role_permission = RolePermission.objects.get(
                role_id=role_id,
                permission_id=permission_id
            )
            role_permission.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        except RolePermission.DoesNotExist:
            return Response(
                {'error': 'Association introuvable'},
                status=status.HTTP_404_NOT_FOUND
            )


class PermissionManagementStatsViewSet(viewsets.ViewSet):
    """
    ViewSet pour les statistiques de gestion des permissions
    """
    permission_classes = [IsAuthenticated, PermissionManagementPermission]
    
    def get_permission_codes(self):
        """Retourner les codes de permission requis"""
        return ['permission_management.view']
    
    def list(self, request):
        """Récupérer les statistiques"""
        # Statistiques des permissions
        permissions_stats = {
            'total_permissions': Permission.objects.count(),
            'active_permissions': Permission.objects.filter(is_active=True).count(),
            'inactive_permissions': Permission.objects.filter(is_active=False).count(),
            'permissions_by_category': {}
        }
        
        # Permissions par catégorie
        categories = Permission.objects.values('category').annotate(
            count=Count('id')
        ).order_by('category')
        
        for category in categories:
            permissions_stats['permissions_by_category'][category['category']] = category['count']
        
        # Statistiques des rôles
        roles_stats = {
            'total_roles': Role.objects.count(),
            'active_roles': Role.objects.filter(is_active=True).count(),
            'inactive_roles': Role.objects.filter(is_active=False).count(),
            'system_roles': Role.objects.filter(is_system_role=True).count(),
            'custom_roles': Role.objects.filter(is_system_role=False).count()
        }
        
        return Response({
            'permissions': permissions_stats,
            'roles': roles_stats
        })
