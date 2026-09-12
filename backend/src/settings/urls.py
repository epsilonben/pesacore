from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PbSettingsViewSet
from .villes_views import VillesViewSet

router = DefaultRouter()
router.register(r'', PbSettingsViewSet, basename='settings')

urlpatterns = [
    path('', include(router.urls)),
    path('villes-ci/', include([
        path('', VillesViewSet.as_view({'get': 'get_villes'}), name='villes-list'),
        path('regions/', VillesViewSet.as_view({'get': 'get_regions'}), name='villes-regions'),
        path('stats/', VillesViewSet.as_view({'get': 'get_villes_stats'}), name='villes-stats'),
    ])),
]