"""
Vues pour la gestion des permissions et rôles dans accounts.
"""
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from django.db.models import Q
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from .models import Permission, RolePermission, Role, UserRole
from weighing.models import PermissionLog
from .permission_serializers import (
    PermissionSerializer, RoleSerializer, RolePermissionSerializer,
    UserRoleSerializer, PermissionLogSerializer, UserPermissionSerializer
)
from core.authorization_catalog import FRONTEND_PERMISSION_CODES
from core.permissions import get_user_permissions, get_user_roles
from core.tenant_context import is_platform_operator
from core.openapi import swagger_fake_queryset
from rest_framework.permissions import IsAdminUser

User = get_user_model()

# Codes alignés sur frontend/src/types/permissions.ts (PERMISSIONS)
ALL_FRONTEND_PERMISSION_CODES = list(FRONTEND_PERMISSION_CODES)


class PermissionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des permissions."""
    queryset = Permission.objects.all()
    serializer_class = PermissionSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method not in ('GET', 'HEAD', 'OPTIONS'):
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filtrer les permissions selon les droits de l'utilisateur."""
        fake = swagger_fake_queryset(self, Permission.objects.all())
        if fake is not None:
            return fake
        user = self.request.user
        user_permissions = get_user_permissions(user)
        
        # Si l'utilisateur a la permission de voir toutes les permissions
        if 'permission_management.view' in user_permissions:
            return Permission.objects.all()
        
        # Sinon, retourner seulement les permissions actives
        return Permission.objects.filter(is_active=True)
    
    @action(detail=False, methods=['get'])
    def by_category(self, request):
        """Récupérer les permissions groupées par catégorie."""
        permissions = self.get_queryset()
        categories = {}
        
        for permission in permissions:
            category = permission.category
            if category not in categories:
                categories[category] = []
            categories[category].append(PermissionSerializer(permission).data)
        
        return Response(categories)
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Récupérer les statistiques des permissions et rôles."""
        from django.db.models import Count

        total_permissions = Permission.objects.count()
        active_permissions = Permission.objects.filter(is_active=True).count()
        inactive_permissions = total_permissions - active_permissions

        total_roles = Role.objects.count()
        active_roles = Role.objects.filter(is_active=True).count()
        inactive_roles = total_roles - active_roles
        total_role_permissions = RolePermission.objects.count()

        from core.authorization_catalog import HISTORICAL_ROLES, STANDARD_ROLES
        system_role_names = set(STANDARD_ROLES) | set(HISTORICAL_ROLES)
        system_roles = Role.objects.filter(name__in=system_role_names).count()

        permissions_by_category = {
            item['category']: item['count']
            for item in Permission.objects.filter(is_active=True)
            .values('category')
            .annotate(count=Count('id'))
            .order_by('category')
        }

        permissions_by_access_level = {
            item['default_access_level']: item['count']
            for item in Permission.objects.filter(is_active=True)
            .values('default_access_level')
            .annotate(count=Count('id'))
            .order_by('default_access_level')
        }

        assigned_permission_ids = RolePermission.objects.values_list('permission_id', flat=True).distinct()
        unassigned_permissions = Permission.objects.filter(is_active=True).exclude(
            id__in=assigned_permission_ids
        ).count()

        roles_summary = []
        for role in Role.objects.annotate(
            perm_count=Count('permissions', distinct=True),
            user_count=Count('users', filter=Q(users__is_active=True), distinct=True),
        ).order_by('-perm_count', 'name'):
            roles_summary.append({
                'id': role.id,
                'name': role.name,
                'display_name': role.name.replace('_', ' ').title(),
                'permissions_count': role.perm_count,
                'users_count': role.user_count,
                'is_active': role.is_active,
                'is_system_role': role.name in system_role_names,
            })

        return Response({
            'permissions': {
                'total_permissions': total_permissions,
                'active_permissions': active_permissions,
                'inactive_permissions': inactive_permissions,
                'permissions_by_category': permissions_by_category,
                'permissions_by_access_level': permissions_by_access_level,
                'unassigned_permissions': unassigned_permissions,
            },
            'roles': {
                'total_roles': total_roles,
                'active_roles': active_roles,
                'inactive_roles': inactive_roles,
                'system_roles': system_roles,
                'custom_roles': max(total_roles - system_roles, 0),
                'total_role_permissions': total_role_permissions,
                'roles_summary': roles_summary,
            },
        })


class RoleViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des rôles."""
    queryset = Role.objects.all()
    serializer_class = RoleSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method not in ('GET', 'HEAD', 'OPTIONS'):
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filtrer les rôles selon les droits de l'utilisateur."""
        fake = swagger_fake_queryset(self, Role.objects.all())
        if fake is not None:
            return fake
        user = self.request.user
        user_permissions = get_user_permissions(user)
        
        # Si l'utilisateur a la permission de voir tous les rôles
        if 'permission_management.view' in user_permissions:
            return Role.objects.all()
        
        # Sinon, retourner seulement les rôles actifs
        return Role.objects.filter(is_active=True)
    
    @action(detail=True, methods=['get'])
    def permissions(self, request, pk=None):
        """Récupérer les permissions d'un rôle."""
        role = self.get_object()
        # Récupérer directement les permissions assignées au rôle
        permissions = Permission.objects.filter(roles__role=role).distinct()
        serializer = PermissionSerializer(permissions, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['get'])
    def users(self, request, pk=None):
        """Récupérer les utilisateurs assignés à un rôle."""
        role = self.get_object()
        user_roles = UserRole.objects.filter(role=role, is_active=True).select_related('user')
        serializer = UserRoleSerializer(user_roles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def assign_permission(self, request, pk=None):
        """Assigner une permission à un rôle."""
        role = self.get_object()
        permission_id = request.data.get('permission_id')
        access_level = request.data.get('access_level', 'read')
        
        try:
            permission = Permission.objects.get(id=permission_id)
            role_permission, created = RolePermission.objects.get_or_create(
                role=role,
                permission=permission,
                defaults={
                    'access_level': access_level,
                    'granted_by': request.user
                }
            )
            
            if not created:
                role_permission.access_level = access_level
                role_permission.granted_by = request.user
                role_permission.save()
            
            serializer = RolePermissionSerializer(role_permission)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Permission.DoesNotExist:
            return Response(
                {'error': 'Permission non trouvée'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class RolePermissionViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des permissions de rôles."""
    queryset = RolePermission.objects.all()
    serializer_class = RolePermissionSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method not in ('GET', 'HEAD', 'OPTIONS'):
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filtrer les permissions de rôles selon les droits de l'utilisateur."""
        fake = swagger_fake_queryset(self, RolePermission.objects.all())
        if fake is not None:
            return fake
        user = self.request.user
        user_permissions = get_user_permissions(user)
        
        # Si l'utilisateur a la permission de voir toutes les permissions
        if 'permission_management.view' in user_permissions:
            return RolePermission.objects.all()
        
        # Sinon, retourner seulement les permissions des rôles actifs
        return RolePermission.objects.filter(
            role__is_active=True,
            permission__is_active=True
        )
    
    @action(detail=False, methods=['delete'])
    def remove(self, request):
        """Supprimer une association rôle-permission par role_id et permission_id."""
        role_id = request.data.get('role_id')
        permission_id = request.data.get('permission_id')
        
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
            return Response({'message': 'Association supprimée avec succès'})
        except RolePermission.DoesNotExist:
            return Response(
                {'error': 'Association introuvable'}, 
                status=status.HTTP_404_NOT_FOUND
            )


class UserRoleViewSet(viewsets.ModelViewSet):
    """ViewSet pour la gestion des rôles utilisateurs."""
    queryset = UserRole.objects.all()
    serializer_class = UserRoleSerializer
    permission_classes = [IsAuthenticated]

    def get_permissions(self):
        if self.request.method not in ('GET', 'HEAD', 'OPTIONS'):
            return [IsAuthenticated(), IsAdminUser()]
        return [IsAuthenticated()]
    
    def get_queryset(self):
        """Filtrer les rôles utilisateurs selon les droits de l'utilisateur."""
        fake = swagger_fake_queryset(self, UserRole.objects.all())
        if fake is not None:
            return fake
        user = self.request.user
        user_permissions = get_user_permissions(user)

        queryset = UserRole.objects.select_related('role', 'user', 'assigned_by')

        # Filtrer par utilisateur cible si demandé
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        if is_platform_operator(user) or 'permission_management.view' in [
            getattr(p, 'name', p) for p in user_permissions
        ]:
            return queryset

        return queryset.filter(user=user, is_active=True)
    
    @action(detail=False, methods=['get'])
    def my_roles(self, request):
        """Récupérer les rôles de l'utilisateur connecté."""
        user_roles = UserRole.objects.filter(
            user=request.user,
            is_active=True
        )
        serializer = UserRoleSerializer(user_roles, many=True)
        return Response(serializer.data)


class PermissionLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour consulter les logs de permissions."""
    queryset = PermissionLog.objects.all()
    serializer_class = PermissionLogSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Filtrer les logs selon les droits de l'utilisateur."""
        fake = swagger_fake_queryset(self, PermissionLog.objects.all())
        if fake is not None:
            return fake
        user = self.request.user
        user_permissions = get_user_permissions(user)
        
        # Si l'utilisateur a la permission de voir tous les logs
        if 'permission_management.view' in user_permissions:
            return PermissionLog.objects.all()
        
        # Sinon, retourner seulement les logs de l'utilisateur
        return PermissionLog.objects.filter(user=user)


class UserPermissionViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet pour consulter les permissions d'un utilisateur."""
    serializer_class = UserPermissionSerializer
    permission_classes = [IsAuthenticated]
    queryset = User.objects.none()
    
    def get_queryset(self):
        """Retourner les permissions de l'utilisateur connecté."""
        fake = swagger_fake_queryset(self, User.objects.all())
        if fake is not None:
            return fake
        return [self.request.user]
    
    def list(self, request):
        """Récupérer toutes les permissions de l'utilisateur connecté."""
        user = request.user
        permissions = get_user_permissions(user)
        roles = get_user_roles(user)
        
        data = {
            'user': {
                'id': user.id,
                'username': user.username,
                'email': user.email
            },
            'permissions': permissions,
            'roles': [role.name for role in roles]
        }
        
        serializer = UserPermissionSerializer(data)
        return Response(serializer.data)
    
    @action(detail=False, methods=['get'])
    def my_permissions(self, request):
        """Récupérer les permissions de l'utilisateur connecté."""
        user = request.user

        # Superuser / staff: accès complet (aligné sur le frontend PERMISSIONS)
        if user.is_superuser or user.is_staff:
            permission_codes = list(
                Permission.objects.filter(is_active=True).values_list('name', flat=True)
            )
            if not permission_codes:
                permission_codes = list(ALL_FRONTEND_PERMISSION_CODES)
            return Response({
                'permissions': [
                    {
                        'id': 0,
                        'name': code,
                        'display_name': code,
                        'description': '',
                        'category': 'ACCESS',
                        'access_level': 'admin',
                        'role_name': 'PLATFORM_SUPER_ADMIN' if user.is_superuser else 'PLATFORM_ADMIN',
                    }
                    for code in permission_codes
                ],
                'permission_codes': permission_codes,
            })

        user_roles = UserRole.objects.filter(user=user, is_active=True)
        
        # Récupérer toutes les permissions des rôles de l'utilisateur
        permissions = []
        permission_codes = []
        seen = set()

        def _append_role_permissions(role, role_name):
            role_permissions = RolePermission.objects.filter(
                role=role,
                permission__is_active=True
            ).select_related('permission')
            for role_permission in role_permissions:
                code = role_permission.permission.name
                if code in seen:
                    continue
                seen.add(code)
                permissions.append({
                    'id': role_permission.permission.id,
                    'name': code,
                    'display_name': role_permission.permission.display_name,
                    'description': role_permission.permission.description,
                    'category': role_permission.permission.category,
                    'access_level': role_permission.access_level,
                    'role_name': role_name,
                })
                permission_codes.append(code)

        for user_role in user_roles:
            _append_role_permissions(user_role.role, user_role.role.name)

        # Compatibilité: les affectations de site portent aussi un rôle métier.
        from sitesmgmt.models import UserSiteAssignment
        for assignment in UserSiteAssignment.objects.filter(user=user, is_active=True).select_related('role'):
            _append_role_permissions(assignment.role, assignment.role.name)
        
        return Response({
            'permissions': permissions,
            'permission_codes': permission_codes
        })
    
    @action(detail=False, methods=['get'])
    def my_roles(self, request):
        """Récupérer les rôles de l'utilisateur connecté."""
        user = request.user
        if user.is_superuser:
            return Response({
                'roles': [{
                    'id': 0,
                    'name': 'PLATFORM_SUPER_ADMIN',
                    'description': 'Super Administrateur de Plateforme',
                    'is_active': True,
                    'assigned_at': timezone.now(),
                    'expires_at': None,
                }]
            })
        if user.is_staff:
            return Response({
                'roles': [{
                    'id': 0,
                    'name': 'PLATFORM_ADMIN',
                    'description': 'Administrateur de Plateforme',
                    'is_active': True,
                    'assigned_at': timezone.now(),
                    'expires_at': None,
                }]
            })

        user_roles = UserRole.objects.filter(
            user=user,
            is_active=True
        ).select_related('role')
        
        roles = []
        for user_role in user_roles:
            role_data = {
                'id': user_role.role.id,
                'name': user_role.role.name,
                'description': user_role.role.description,
                'is_active': user_role.role.is_active,
                'assigned_at': user_role.assigned_at,
                'expires_at': user_role.expires_at
            }
            roles.append(role_data)
        
        return Response({'roles': roles})
