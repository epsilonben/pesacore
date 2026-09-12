from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'ponts-bascule', views.PontBasculeViewSet, basename='pont-bascule')

app_name = 'pont_bascule'

urlpatterns = [
    path('', include(router.urls)),
]
