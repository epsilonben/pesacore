"""
Vues de diagnostic pour vérifier les données dans la base
"""
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.contrib.auth import get_user_model
from sitesmgmt.models import Tenant
from .models import TenantUser

User = get_user_model()

@csrf_exempt
@require_http_methods(["GET"])
def debug_tenant_users(request, tenant_id):
    """
    Endpoint de diagnostic pour vérifier les utilisateurs d'un tenant
    """
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated or not (user.is_staff or user.is_superuser):
        return JsonResponse({'error': 'Authentification plateforme requise'}, status=403)
    try:
        # Vérifier que le tenant existe
        try:
            tenant = Tenant.objects.get(id=tenant_id)
        except Tenant.DoesNotExist:
            return JsonResponse({
                'error': f'Tenant avec ID {tenant_id} non trouvé',
                'tenant_id': tenant_id
            }, status=404)
        
        # Récupérer tous les TenantUser pour ce tenant
        tenant_users = TenantUser.objects.filter(
            tenant=tenant
        ).select_related('user', 'assigned_by')
        
        # Récupérer tous les utilisateurs du tenant (actifs et inactifs)
        all_tenant_users = TenantUser.objects.filter(
            tenant=tenant
        ).select_related('user')
        
        # Compter les utilisateurs actifs
        active_tenant_users = TenantUser.objects.filter(
            tenant=tenant,
            is_active=True
        ).select_related('user')
        
        # Sérialiser les données
        users_data = []
        for tenant_user in tenant_users:
            users_data.append({
                'tenant_user_id': tenant_user.id,
                'user_id': tenant_user.user.id,
                'user_username': tenant_user.user.username,
                'user_email': tenant_user.user.email,
                'user_first_name': tenant_user.user.first_name,
                'user_last_name': tenant_user.user.last_name,
                'role': tenant_user.role,
                'is_active': tenant_user.is_active,
                'assigned_at': tenant_user.assigned_at.isoformat(),
                'expires_at': tenant_user.expires_at.isoformat() if tenant_user.expires_at else None,
                'notes': tenant_user.notes,
                'assigned_by': tenant_user.assigned_by.username if tenant_user.assigned_by else None
            })
        
        return JsonResponse({
            'tenant': {
                'id': tenant.id,
                'name': tenant.name,
                'code': tenant.code
            },
            'statistics': {
                'total_tenant_users': all_tenant_users.count(),
                'active_tenant_users': active_tenant_users.count(),
                'inactive_tenant_users': all_tenant_users.count() - active_tenant_users.count()
            },
            'tenant_users': users_data,
            'message': f'Diagnostic pour le tenant {tenant.name} (ID: {tenant_id})'
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Erreur lors du diagnostic: {str(e)}',
            'tenant_id': tenant_id
        }, status=500)

@csrf_exempt
@require_http_methods(["GET"])
def debug_all_tenant_users(request):
    """
    Endpoint de diagnostic pour voir tous les TenantUser
    """
    user = getattr(request, 'user', None)
    if not user or not user.is_authenticated or not (user.is_staff or user.is_superuser):
        return JsonResponse({'error': 'Authentification plateforme requise'}, status=403)
    try:
        # Récupérer tous les TenantUser
        all_tenant_users = TenantUser.objects.all().select_related('user', 'tenant', 'assigned_by')
        
        # Sérialiser les données
        users_data = []
        for tenant_user in all_tenant_users:
            users_data.append({
                'tenant_user_id': tenant_user.id,
                'tenant_id': tenant_user.tenant.id,
                'tenant_name': tenant_user.tenant.name,
                'user_id': tenant_user.user.id,
                'user_username': tenant_user.user.username,
                'user_email': tenant_user.user.email,
                'role': tenant_user.role,
                'is_active': tenant_user.is_active,
                'assigned_at': tenant_user.assigned_at.isoformat(),
                'assigned_by': tenant_user.assigned_by.username if tenant_user.assigned_by else None
            })
        
        return JsonResponse({
            'total_count': all_tenant_users.count(),
            'tenant_users': users_data,
            'message': 'Tous les TenantUser de la base de données'
        })
        
    except Exception as e:
        return JsonResponse({
            'error': f'Erreur lors du diagnostic: {str(e)}'
        }, status=500)
