"""
Modèles pour la gestion de la plateforme multi-tenant.
"""
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver
import uuid


class PlatformRole(models.Model):
    """
    Rôles spécifiques à la gestion de la plateforme.
    """
    ROLE_TYPE_CHOICES = [
        ('PLATFORM', 'Rôle de plateforme'),
        ('TENANT', 'Rôle de tenant'),
        ('SITE', 'Rôle de site'),
        ('OPERATIONAL', 'Rôle opérationnel'),
    ]
    
    name = models.CharField(
        _('Nom du rôle'),
        max_length=100,
        unique=True,
        help_text=_('Nom unique du rôle (ex: PLATFORM_SUPER_ADMIN)')
    )
    display_name = models.CharField(
        _('Nom d\'affichage'),
        max_length=200,
        help_text=_('Nom d\'affichage du rôle')
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        help_text=_('Description détaillée du rôle')
    )
    role_type = models.CharField(
        _('Type de rôle'),
        max_length=20,
        choices=ROLE_TYPE_CHOICES,
        help_text=_('Type de rôle dans la hiérarchie')
    )
    level = models.IntegerField(
        _('Niveau'),
        default=0,
        help_text=_('Niveau hiérarchique (0 = plus élevé)')
    )
    is_system_role = models.BooleanField(
        _('Rôle système'),
        default=False,
        help_text=_('Indique si c\'est un rôle système non modifiable')
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
        help_text=_('Indique si le rôle est actif')
    )
    created_at = models.DateTimeField(
        _('Créé le'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('Mis à jour le'),
        auto_now=True
    )
    
    class Meta:
        verbose_name = _('Rôle de plateforme')
        verbose_name_plural = _('Rôles de plateforme')
        ordering = ['level', 'name']
        indexes = [
            models.Index(fields=['role_type', 'level']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return f"{self.display_name} ({self.name})"


class TenantCreationLog(models.Model):
    """
    Log des créations de tenants pour audit.
    """
    ACTION_CHOICES = [
        ('TENANT_CREATED', 'Tenant créé'),
        ('ADMIN_ASSIGNED', 'Administrateur assigné'),
        ('DEFAULT_SITE_CREATED', 'Site par défaut créé'),
        ('CREDENTIALS_SENT', 'Credentials envoyés'),
        ('TENANT_ACTIVATED', 'Tenant activé'),
        ('TENANT_DEACTIVATED', 'Tenant désactivé'),
        ('TENANT_DELETED', 'Tenant supprimé'),
    ]
    
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='creation_logs',
        verbose_name=_('Tenant')
    )
    admin_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tenant_creation_logs',
        verbose_name=_('Utilisateur admin'),
        null=True,
        blank=True
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='created_tenant_logs',
        verbose_name=_('Créé par')
    )
    action = models.CharField(
        _('Action'),
        max_length=50,
        choices=ACTION_CHOICES,
        help_text=_('Type d\'action effectuée')
    )
    details = models.JSONField(
        _('Détails'),
        default=dict,
        help_text=_('Détails supplémentaires de l\'action')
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
        verbose_name = _('Log de création de tenant')
        verbose_name_plural = _('Logs de création de tenants')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['tenant', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['created_by', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.tenant.name} - {self.get_action_display()} ({self.timestamp})"


class TenantInvitation(models.Model):
    """
    Invitations pour rejoindre un tenant.
    """
    STATUS_CHOICES = [
        ('PENDING', 'En attente'),
        ('ACCEPTED', 'Acceptée'),
        ('DECLINED', 'Refusée'),
        ('EXPIRED', 'Expirée'),
        ('CANCELLED', 'Annulée'),
    ]
    
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='invitations',
        verbose_name=_('Tenant')
    )
    email = models.EmailField(
        _('Email'),
        help_text=_('Email de la personne invitée')
    )
    first_name = models.CharField(
        _('Prénom'),
        max_length=100,
        blank=True
    )
    last_name = models.CharField(
        _('Nom'),
        max_length=100,
        blank=True
    )
    role = models.ForeignKey(
        PlatformRole,
        on_delete=models.CASCADE,
        verbose_name=_('Rôle')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site spécifique (optionnel)')
    )
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='sent_invitations',
        verbose_name=_('Invité par')
    )
    token = models.CharField(
        _('Token'),
        max_length=100,
        unique=True,
        help_text=_('Token unique pour l\'invitation')
    )
    expires_at = models.DateTimeField(
        _('Expire le'),
        help_text=_('Date d\'expiration de l\'invitation')
    )
    status = models.CharField(
        _('Statut'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING'
    )
    accepted_at = models.DateTimeField(
        _('Accepté le'),
        null=True,
        blank=True
    )
    accepted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='accepted_invitations',
        verbose_name=_('Accepté par')
    )
    created_at = models.DateTimeField(
        _('Créé le'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('Mis à jour le'),
        auto_now=True
    )
    
    class Meta:
        verbose_name = _('Invitation tenant')
        verbose_name_plural = _('Invitations tenant')
        unique_together = ['tenant', 'email']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['token']),
            models.Index(fields=['status', 'expires_at']),
            models.Index(fields=['tenant', 'status']),
        ]
    
    def __str__(self):
        return f"{self.email} -> {self.tenant.name} ({self.get_status_display()})"
    
    def is_expired(self):
        """Vérifier si l'invitation a expiré."""
        return timezone.now() > self.expires_at
    
    def save(self, *args, **kwargs):
        if not self.token:
            self.token = str(uuid.uuid4())
        super().save(*args, **kwargs)


class PlatformAuditLog(models.Model):
    """
    Log d'audit pour les actions de la plateforme.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='platform_audit_logs',
        verbose_name=_('Utilisateur')
    )
    action = models.CharField(
        _('Action'),
        max_length=100,
        help_text=_('Action effectuée')
    )
    resource_type = models.CharField(
        _('Type de ressource'),
        max_length=50,
        help_text=_('Type de ressource (tenant, user, site, etc.)')
    )
    resource_id = models.IntegerField(
        _('ID de la ressource'),
        null=True,
        blank=True,
        help_text=_('ID de la ressource affectée')
    )
    resource_name = models.CharField(
        _('Nom de la ressource'),
        max_length=200,
        blank=True,
        help_text=_('Nom de la ressource affectée')
    )
    details = models.JSONField(
        _('Détails'),
        default=dict,
        help_text=_('Détails supplémentaires')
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
    timestamp = models.DateTimeField(
        _('Horodatage'),
        auto_now_add=True
    )
    
    class Meta:
        verbose_name = _('Log d\'audit plateforme')
        verbose_name_plural = _('Logs d\'audit plateforme')
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['user', 'timestamp']),
            models.Index(fields=['action', 'timestamp']),
            models.Index(fields=['resource_type', 'resource_id']),
            models.Index(fields=['timestamp']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.action} ({self.timestamp})"


class PlatformConfiguration(models.Model):
    """
    Configuration globale de la plateforme.
    """
    key = models.CharField(
        _('Clé'),
        max_length=100,
        unique=True,
        help_text=_('Clé de configuration')
    )
    value = models.JSONField(
        _('Valeur'),
        help_text=_('Valeur de configuration')
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        help_text=_('Description de la configuration')
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True
    )
    created_at = models.DateTimeField(
        _('Créé le'),
        auto_now_add=True
    )
    updated_at = models.DateTimeField(
        _('Mis à jour le'),
        auto_now=True
    )
    updated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Mis à jour par')
    )
    
    class Meta:
        verbose_name = _('Configuration plateforme')
        verbose_name_plural = _('Configurations plateforme')
        ordering = ['key']
    
    def __str__(self):
        return f"{self.key} = {self.value}"


# Signal pour créer automatiquement les groupes Django
@receiver(post_save, sender=PlatformRole)
def create_platform_role_group(sender, instance, created, **kwargs):
    """
    Créer automatiquement un groupe Django pour chaque rôle de plateforme.
    """
    if created:
        group_name = f"platform_{instance.name.lower()}"
        Group.objects.get_or_create(name=group_name)


class TenantUser(models.Model):
    """
    Modèle pour associer des utilisateurs directement à un tenant avec des rôles spécifiques.
    Les utilisateurs avec ce modèle peuvent administrer tous les sites du tenant.
    """
    ROLE_CHOICES = [
        ('TENANT_OWNER', 'Propriétaire du tenant'),
        ('TENANT_ADMIN', 'Administrateur du tenant'),
        ('TENANT_MANAGER', 'Gestionnaire du tenant'),
    ]
    
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tenant_assignments',
        help_text=_('Utilisateur assigné au tenant')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='tenant_users',
        help_text=_('Tenant auquel l\'utilisateur est assigné')
    )
    role = models.CharField(
        _('Rôle'),
        max_length=20,
        choices=ROLE_CHOICES,
        help_text=_('Rôle de l\'utilisateur dans le tenant')
    )
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
        help_text=_('Indique si l\'assignation est active')
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_tenant_users',
        help_text=_('Utilisateur qui a effectué l\'assignation')
    )
    assigned_at = models.DateTimeField(
        _('Assigné le'),
        auto_now_add=True,
        help_text=_('Date d\'assignation')
    )
    expires_at = models.DateTimeField(
        _('Expire le'),
        null=True,
        blank=True,
        help_text=_('Date d\'expiration de l\'assignation (optionnel)')
    )
    notes = models.TextField(
        _('Notes'),
        blank=True,
        help_text=_('Notes additionnelles sur l\'assignation')
    )
    
    class Meta:
        db_table = 'tenant_users'
        verbose_name = _('Utilisateur de tenant')
        verbose_name_plural = _('Utilisateurs de tenant')
        unique_together = ['user', 'tenant']
        constraints = [
            # Contrainte pour s'assurer qu'il n'y a qu'un seul TENANT_OWNER par tenant
            models.UniqueConstraint(
                fields=['tenant', 'role'],
                condition=models.Q(role='TENANT_OWNER', is_active=True),
                name='unique_tenant_owner_per_tenant'
            )
        ]
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.tenant.name} ({self.get_role_display()})"
    
    def clean(self):
        """
        Validation personnalisée pour s'assurer qu'il n'y a qu'un seul TENANT_OWNER par tenant.
        """
        from django.core.exceptions import ValidationError
        
        if self.role == 'TENANT_OWNER' and self.is_active:
            # Vérifier s'il existe déjà un TENANT_OWNER actif pour ce tenant
            existing_owner = TenantUser.objects.filter(
                tenant=self.tenant,
                role='TENANT_OWNER',
                is_active=True
            ).exclude(pk=self.pk)
            
            if existing_owner.exists():
                raise ValidationError(
                    f'Il ne peut y avoir qu\'un seul TENANT_OWNER actif par tenant. '
                    f'Un TENANT_OWNER existe déjà pour le tenant {self.tenant.name}.'
                )
    
    def save(self, *args, **kwargs):
        """
        Surcharger save pour appliquer la validation clean.
        """
        self.clean()
        super().save(*args, **kwargs)


