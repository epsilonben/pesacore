from django.urls import path
from .villes_views import VillesViewSet

urlpatterns = [
    path('', VillesViewSet.as_view({'get': 'get_villes'}), name='villes-list'),
    path('regions/', VillesViewSet.as_view({'get': 'get_regions'}), name='villes-regions'),
    path('stats/', VillesViewSet.as_view({'get': 'get_villes_stats'}), name='villes-stats'),
]
