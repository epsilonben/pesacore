"""
URLs for sitesmgmt app.
"""
from django.urls import path
from . import views

app_name = 'sitesmgmt'

urlpatterns = [
    # Site management
    path('', views.SiteListView.as_view(), name='site-list'),
    path('<int:pk>/', views.SiteDetailView.as_view(), name='site-detail'),
    
    # Multi-site functionality
    path('my-sites/', views.MySitesView.as_view(), name='my-sites'),
    path('active/', views.ActiveSiteView.as_view(), name='active-site'),
    path('switch/', views.switch_site, name='switch-site'),
    path('create/', views.create_site, name='create-site'),
    path('set-default/', views.set_default_site, name='set-default-site'),
    path('statistics/', views.site_statistics, name='site-statistics'),
    
    # User-site assignments - SUPPRIME (deplace vers administration)
    # path('assign-user/', views.assign_user_to_site, name='assign-user'),
    # path('remove-user/<int:user_id>/<int:site_id>/', views.remove_user_from_site, name='remove-user'),
    # path('set-default-site/<int:user_id>/<int:site_id>/', views.set_default_site, name='set-default-site'),
    
    # Tenant management
    path('tenants/', views.get_tenants, name='tenant-list'),
    path('tenants/create/', views.create_tenant, name='create-tenant'),
    path('tenants/<int:tenant_id>/', views.update_tenant, name='update-tenant'),
    path('tenants/<int:tenant_id>/delete/', views.delete_tenant, name='delete-tenant'),
    path('tenants/<int:tenant_id>/block/', views.block_tenant, name='block-tenant'),
    path('tenants/<int:tenant_id>/unblock/', views.unblock_tenant, name='unblock-tenant'),
    
    # Site blocking
    path('<int:site_id>/block/', views.block_site, name='block-site'),
    path('<int:site_id>/unblock/', views.unblock_site, name='unblock-site'),
]
