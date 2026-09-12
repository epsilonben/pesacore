"""
Site management models for Pesacore API.
"""
from django.db import models
from django.contrib.auth.models import Group
from django.utils.translation import gettext_lazy as _
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.conf import settings


class Tenant(models.Model):
    """
    Tenant model for multi-tenant functionality.
    """
    name = models.CharField(
        _('Nom du tenant'),
        max_length=100,
        help_text=_('Nom de l\'organisation ou entreprise')
    )
    
    code = models.CharField(
        _('Code tenant'),
        max_length=20,
        unique=True,
        help_text=_('Code unique du tenant (ex: PESACORE, CLIENT01)')
    )
    
    description = models.TextField(
        _('Description'),
        blank=True,
        null=True,
        help_text=_('Description du tenant')
    )
    
    contact_email = models.EmailField(
        _('Email de contact'),
        blank=True,
        null=True,
        help_text=_('Email de contact du tenant')
    )
    
    contact_phone = models.CharField(
        _('Téléphone de contact'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numéro de téléphone de contact')
    )
    
    address = models.TextField(
        _('Adresse'),
        blank=True,
        null=True,
        help_text=_('Adresse complète du tenant')
    )
    
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
        help_text=_('Indique si le tenant est actif')
    )
    
    created_at = models.DateTimeField(
        _('Créé le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('Mis à jour le'),
        auto_now=True
    )
    
    # Champs de blocage
    is_blocked = models.BooleanField(
        _('Bloqué'),
        default=False,
        help_text=_('Indique si le tenant est bloqué')
    )
    
    blocked_at = models.DateTimeField(
        _('Bloqué le'),
        null=True,
        blank=True,
        help_text=_('Date et heure du blocage')
    )
    
    blocked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tenants_blocked',
        verbose_name=_('Bloqué par'),
        help_text=_('Utilisateur qui a bloqué le tenant')
    )
    
    block_reason = models.TextField(
        _('Motif du blocage'),
        max_length=500,
        null=True,
        blank=True,
        help_text=_('Raison du blocage du tenant')
    )
    
    class Meta:
        verbose_name = _('Tenant')
        verbose_name_plural = _('Tenants')
        ordering = ['name']
        
    def __str__(self):
        return f"{self.name} ({self.code})"


class Site(models.Model):
    """
    Site model for multi-site functionality.
    """
    SITE_TYPE_CHOICES = [
        ('STANDARD', _('Site standard')),
        ('INDUSTRIAL', _('Site industriel')),
        ('MOBILE', _('Site mobile')),
        ('WAREHOUSE', _('Entrepot')),
    ]
    
    tenant = models.ForeignKey(
        Tenant,
        on_delete=models.CASCADE,
        related_name='sites',
        verbose_name=_('Tenant'),
        help_text=_('Tenant proprietaire du site')
    )
    
    name = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom du site')
    )
    
    code = models.CharField(
        _('Code'),
        max_length=10,
        unique=True,
        help_text=_('Code unique du site (ex: ABJ, BOU)')
    )
    
    site_type = models.CharField(
        _('Type de site'),
        max_length=20,
        choices=SITE_TYPE_CHOICES,
        default='STANDARD',
        help_text=_('Type de site')
    )
    
    timezone = models.CharField(
        _('Fuseau horaire'),
        max_length=50,
        default='Africa/Abidjan',
        help_text=_('Fuseau horaire du site')
    )
    
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
        help_text=_('Indique si le site est actif')
    )
    
    address = models.TextField(
        _('Adresse'),
        blank=True,
        help_text=_('Adresse complete du site')
    )
    
    contact_phone = models.CharField(
        _('Telephone de contact'),
        max_length=20,
        blank=True,
        help_text=_('Numero de telephone de contact du site')
    )
    
    contact_email = models.EmailField(
        _('Email de contact'),
        blank=True,
        help_text=_('Email de contact du site')
    )
    
    # Parametres specifiques au site
    params_pont = models.JSONField(
        _('Parametres pont bascule'),
        default=dict,
        blank=True,
        help_text=_('Parametres specifiques aux ponts bascules du site')
    )
    
    params_reseau = models.JSONField(
        _('Parametres reseau'),
        default=dict,
        blank=True,
        help_text=_('Parametres reseau du site')
    )
    
    created_at = models.DateTimeField(
        _('Cree le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('Mis a jour le'),
        auto_now=True
    )
    
    # Champs de blocage
    is_blocked = models.BooleanField(
        _('Bloque'),
        default=False,
        help_text=_('Indique si le site est bloque')
    )
    
    blocked_at = models.DateTimeField(
        _('Bloque le'),
        null=True,
        blank=True,
        help_text=_('Date et heure du blocage')
    )
    
    blocked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sites_blocked',
        verbose_name=_('Bloque par'),
        help_text=_('Utilisateur qui a bloque le site')
    )
    
    block_reason = models.TextField(
        _('Motif du blocage'),
        max_length=500,
        null=True,
        blank=True,
        help_text=_('Raison du blocage du site')
    )
    
    class Meta:
        verbose_name = _('Site')
        verbose_name_plural = _('Sites')
        ordering = ['name']
        indexes = [
            models.Index(fields=['tenant', 'is_active']),
            models.Index(fields=['code']),
        ]
        
    def __str__(self):
        return f"{self.name} ({self.code}) - {self.tenant.name}"
    
    def save(self, *args, **kwargs):
        """
        Create admin group for site on save.
        """
        super().save(*args, **kwargs)
        
        # Create admin group for this site if it doesn't exist
        admin_group_name = f"{self.code}_admin"
        Group.objects.get_or_create(name=admin_group_name)


class SiteSwitchLog(models.Model):
    """
    Log des changements de site pour audit.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='site_switches',
        verbose_name=_('Utilisateur')
    )
    
    from_site = models.ForeignKey(
        Site,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='switches_from',
        verbose_name=_('Site de depart')
    )
    
    to_site = models.ForeignKey(
        Site,
        on_delete=models.CASCADE,
        related_name='switches_to',
        verbose_name=_('Site de destination')
    )
    
    timestamp = models.DateTimeField(
        _('Horodatage'),
        auto_now_add=True
    )
    
    ip_address = models.GenericIPAddressField(
        _('Adresse IP'),
        null=True,
        blank=True
    )
    
    user_agent = models.TextField(
        _('User Agent'),
        blank=True
    )
    
    class Meta:
        verbose_name = _('Log de changement de site')
        verbose_name_plural = _('Logs de changement de site')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['timestamp']),
        ]
        
    def __str__(self):
        return f"{self.user.username}: {self.from_site.code if self.from_site else 'Aucun'} → {self.to_site.code}"


class UserSiteAssignment(models.Model):
    """Modele pour les assignations utilisateur-site-role"""
    SESSION_TYPE_CHOICES = [
        ('PERMANENTE', 'Session permanente'),
        ('TEMPORAIRE', 'Session temporaire'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='site_assignments')
    site = models.ForeignKey('sitesmgmt.Site', on_delete=models.CASCADE, related_name='user_assignments')
    role = models.ForeignKey('accounts.Role', on_delete=models.CASCADE, related_name='user_assignments')
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES, default='PERMANENTE')
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_default = models.BooleanField(default=False, help_text='Indique si c\'est le site par défaut pour l\'utilisateur')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_assignments')
    
    class Meta:
        db_table = 'user_site_assignments'
        verbose_name = 'Assignation utilisateur-site'
        verbose_name_plural = 'Assignations utilisateur-site'
        unique_together = ['user', 'site', 'role']
        indexes = [
            models.Index(fields=['user', 'site']),
            models.Index(fields=['session_type', 'is_active']),
            models.Index(fields=['starts_at', 'ends_at']),
            models.Index(fields=['user', 'is_default']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.site.name} ({self.role.name})"
    
    def is_expired(self):
        """Verifier si une session temporaire est expiree"""
        if self.session_type == 'TEMPORAIRE' and self.ends_at:
            return timezone.now() > self.ends_at
        return False
    
    def clean(self):
        """Validation des donnees"""
        from django.core.exceptions import ValidationError
        
        if self.session_type == 'TEMPORAIRE':
            if not self.starts_at or not self.ends_at:
                raise ValidationError('Les dates de debut et de fin sont requises pour une session temporaire')
            
            if self.starts_at >= self.ends_at:
                raise ValidationError('La date de fin doit etre posterieure a la date de debut')
            
            if self.starts_at < timezone.now():
                raise ValidationError('La date de debut ne peut pas etre dans le passe')
    
    def save(self, *args, **kwargs):
        """
        Gerer la logique de site par defaut.
        Si ce site est defini comme site par defaut, desactiver les autres sites par defaut pour cet utilisateur.
        """
        if self.is_default and self.is_active:
            # Desactiver tous les autres sites par defaut pour cet utilisateur
            UserSiteAssignment.objects.filter(
                user=self.user,
                is_default=True,
                is_active=True
            ).exclude(id=self.id).update(is_default=False)
        
        super().save(*args, **kwargs)


class UserSiteSession(models.Model):
    """Modele pour les sessions utilisateur sur un site"""
    SESSION_TYPE_CHOICES = [
        ('PERMANENTE', 'Session permanente'),
        ('TEMPORAIRE', 'Session temporaire'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='site_sessions')
    site = models.ForeignKey('sitesmgmt.Site', on_delete=models.CASCADE, related_name='user_sessions')
    assignment = models.ForeignKey(UserSiteAssignment, on_delete=models.CASCADE, related_name='assignment_sessions')
    session_type = models.CharField(max_length=20, choices=SESSION_TYPE_CHOICES)
    starts_at = models.DateTimeField()
    ends_at = models.DateTimeField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'user_site_sessions'
        verbose_name = 'Session utilisateur-site'
        verbose_name_plural = 'Sessions utilisateur-site'
        indexes = [
            models.Index(fields=['user', 'site', 'is_active']),
            models.Index(fields=['session_type', 'starts_at', 'ends_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.site.name} ({self.session_type})"
    
    def is_expired(self):
        """Verifier si la session est expiree"""
        if self.session_type == 'TEMPORAIRE' and self.ends_at:
            return timezone.now() > self.ends_at
        return False


