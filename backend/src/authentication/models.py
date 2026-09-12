from django.db import models
from django.conf import settings
from django.contrib.auth.models import User
from django.utils import timezone
import secrets
import string

class TwoFactorAuth(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='two_factor_auth'
    )
    is_enabled = models.BooleanField(default=False)
    secret_key = models.CharField(max_length=32, blank=True)
    backup_codes = models.JSONField(default=list, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def generate_secret_key(self):
        """Genere une cle secrete pour l'authentification 2FA"""
        return secrets.token_hex(16)

    def generate_backup_codes(self, count=8):
        """Genere des codes de sauvegarde"""
        codes = []
        for _ in range(count):
            code = ''.join(secrets.choice(string.digits) for _ in range(8))
            codes.append(code)
        return codes

    def save(self, *args, **kwargs):
        if not self.secret_key:
            self.secret_key = self.generate_secret_key()
        if not self.backup_codes:
            self.backup_codes = self.generate_backup_codes()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Authentification a deux facteurs"
        verbose_name_plural = "Authentifications a deux facteurs"


class EmailVerificationCode(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='email_codes'
    )
    code = models.CharField(max_length=6)
    email = models.EmailField()
    is_used = models.BooleanField(default=False)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def is_expired(self):
        """Verifie si le code a expire"""
        return timezone.now() > self.expires_at
    
    def is_valid(self):
        """Verifie si le code est valide et non expire"""
        return not self.is_used and not self.is_expired()
    
    def mark_as_used(self):
        """Marque le code comme utilise"""
        self.is_used = True
        self.save()
    
    class Meta:
        verbose_name = "Code de verification email"
        verbose_name_plural = "Codes de verification email"


class LoginAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='login_attempts'
    )
    ip_address = models.GenericIPAddressField()
    user_agent = models.TextField(blank=True)
    success = models.BooleanField(default=False)
    two_factor_required = models.BooleanField(default=False)
    two_factor_success = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Tentative de connexion"
        verbose_name_plural = "Tentatives de connexion"
