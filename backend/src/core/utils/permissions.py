"""
Custom permission classes for Pesacore API.
"""
from rest_framework import permissions
from django.contrib.auth.models import Group


class IsSiteUser(permissions.BasePermission):
    """
    Permission to check if user has access to a specific site.
    """
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user has access to the object's site.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can access everything
        if request.user.is_superuser:
            return True
            
        # Check if object has a site attribute
        if hasattr(obj, 'site'):
            from sitesmgmt.models import UserSiteAssignment
            return UserSiteAssignment.objects.filter(
                user=request.user,
                site=obj.site,
                is_active=True
            ).exists()
            
        return True


class IsSiteAdmin(permissions.BasePermission):
    """
    Permission to check if user is admin of a specific site.
    """
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is admin of the object's site.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can access everything
        if request.user.is_superuser:
            return True
            
        # Check if object has a site attribute
        if hasattr(obj, 'site'):
            # Check if user is in admin group for this site
            admin_group = Group.objects.filter(name=f"{obj.site.code}_admin").first()
            if admin_group and request.user in admin_group.user_set.all():
                return True
                
        return False


class IsOwnerOrSiteAdmin(permissions.BasePermission):
    """
    Permission to check if user is owner or site admin.
    """
    
    def has_permission(self, request, view):
        """
        Check if user is authenticated.
        """
        return request.user.is_authenticated
    
    def has_object_permission(self, request, view, obj):
        """
        Check if user is owner or site admin.
        """
        if not request.user.is_authenticated:
            return False
            
        # Superusers can access everything
        if request.user.is_superuser:
            return True
            
        # Check if user is owner
        if hasattr(obj, 'created_by') and obj.created_by == request.user:
            return True
            
        # Check if user is site admin
        if hasattr(obj, 'site'):
            admin_group = Group.objects.filter(name=f"{obj.site.code}_admin").first()
            if admin_group and request.user in admin_group.user_set.all():
                return True
                
        return False
