from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import AccessRequestAdminViewSet, AccessRequestCreateView, ContactCreateView

router = DefaultRouter()
router.register(r'access-requests', AccessRequestAdminViewSet, basename='public-access-request-admin')

urlpatterns = [
    path('access-requests/', AccessRequestCreateView.as_view(), name='public-access-request-create'),
    path('contact/', ContactCreateView.as_view(), name='public-contact-create'),
    path('admin/', include(router.urls)),
]
