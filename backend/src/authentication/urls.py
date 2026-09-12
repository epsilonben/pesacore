from django.urls import path
from . import views

urlpatterns = [
    # Authentification de base
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('token/refresh/', views.refresh_token_view, name='refresh_token'),
    # Authentification a deux facteurs
    path('verify-two-factor/', views.verify_two_factor, name='verify_two_factor'),
    path('resend-verification-code/', views.resend_verification_code, name='resend_verification_code'),
    path('setup-two-factor/', views.setup_two_factor, name='setup_two_factor'),
    path('verify-totp-code/', views.verify_totp_code, name='verify_totp_code'),
    path('verify-backup-code/', views.verify_backup_code, name='verify_backup_code'),
    path('disable-two-factor/', views.disable_two_factor, name='disable_two_factor'),
    path('two-factor-status/', views.two_factor_status, name='two_factor_status'),

    # Profil utilisateur
    path('user-profile/', views.user_profile, name='user_profile'),
]
