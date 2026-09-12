from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone
from django.conf import settings
from datetime import timedelta
import uuid


class User(AbstractUser):
    """Modele utilisateur personnalise"""
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username


class Role(models.Model):
    """Modele pour les roles utilisateur"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'roles'
        ordering = ['name']

    def __str__(self):
        return self.name


class UserSession(models.Model):
    """Modele pour gerer les sessions actives des utilisateurs"""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_sessions')
    session_key = models.CharField(max_length=40, unique=True)
    device_name = models.CharField(max_length=255, blank=True)
    device_type = models.CharField(max_length=50, choices=[
        ('desktop', 'Ordinateur de bureau'),
        ('mobile', 'Mobile'),
        ('tablet', 'Tablette'),
        ('unknown', 'Inconnu')
    ], default='unknown')
    browser = models.CharField(max_length=100, blank=True)
    os = models.CharField(max_length=100, blank=True)
    ip_address = models.GenericIPAddressField()
    location = models.CharField(max_length=255, blank=True)
    user_agent = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    last_activity = models.DateTimeField(auto_now=True)
    expires_at = models.DateTimeField()

    class Meta:
        db_table = 'user_sessions'
        ordering = ['-last_activity']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['session_key']),
            models.Index(fields=['last_activity']),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.device_name} ({self.ip_address})"

    def is_expired(self):
        """Verifie si la session est expiree"""
        return timezone.now() > self.expires_at

    def update_activity(self):
        """Met a jour la derniere activite"""
        self.last_activity = timezone.now()
        self.save(update_fields=['last_activity'])

    @classmethod
    def deactivate_stale_sessions(cls, hours=72):
        """Désactive les sessions sans activité récente."""
        threshold = timezone.now() - timedelta(hours=hours)
        return cls.objects.filter(is_active=True, last_activity__lt=threshold).update(is_active=False)

    @classmethod
    def cleanup_expired_sessions(cls):
        """Nettoie les sessions expirees"""
        expired_sessions = cls.objects.filter(
            expires_at__lt=timezone.now()
        )
        count = expired_sessions.count()
        expired_sessions.delete()
        return count


class Permission(models.Model):
    """Modèle pour définir les permissions disponibles dans l'application."""
    
    # Catégories de permissions
    CATEGORY_CHOICES = [
        ('ACCESS', 'Accès'),
        ('USER_MANAGEMENT', 'Gestion des utilisateurs'),
        ('SYSTEM_CONFIG', 'Configuration système'),
        ('WEIGHING', 'Pesée'),
        ('QUALITY_ANALYSIS', 'Analyse qualité'),
        ('TICKET_GENERATION', 'Génération de tickets'),
        ('WEIGHING_CANCELLATION', 'Annulation de pesée'),
        ('REJECTION', 'Refoulement'),
        ('STOCK_MANAGEMENT', 'Gestion du stock'),
        ('STATISTICS_REPORTS', 'Statistiques & Rapports'),
        ('EXPORT', 'Export Excel / PDF'),
        ('MULTI_SITE', 'Gestion multi-sites'),
        ('AUDIT', 'Audit'),
    ]
    
    # Niveaux d'accès
    ACCESS_LEVEL_CHOICES = [
        ('read', 'Lecture'),
        ('write', 'Écriture'),
        ('admin', 'Administration'),
    ]
    
    name = models.CharField(
        max_length=100,
        unique=True,
        help_text="Nom unique de la permission"
    )
    display_name = models.CharField(
        max_length=200,
        help_text="Nom d'affichage de la permission"
    )
    description = models.TextField(
        blank=True,
        help_text="Description détaillée de la permission"
    )
    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        help_text="Catégorie de la permission"
    )
    default_access_level = models.CharField(
        max_length=20,
        choices=ACCESS_LEVEL_CHOICES,
        default='read',
        help_text="Niveau d'accès par défaut"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si la permission est active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'permissions'
        verbose_name = "Permission"
        verbose_name_plural = "Permissions"
        ordering = ['category', 'name']
    
    def __str__(self):
        return f"{self.display_name} ({self.name})"


class RolePermission(models.Model):
    """Modèle de liaison entre les rôles et les permissions."""
    
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='permissions'
    )
    permission = models.ForeignKey(
        Permission,
        on_delete=models.CASCADE,
        related_name='roles'
    )
    access_level = models.CharField(
        max_length=20,
        choices=Permission.ACCESS_LEVEL_CHOICES,
        help_text="Niveau d'accès spécifique pour ce rôle"
    )
    granted_at = models.DateTimeField(auto_now_add=True)
    granted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='granted_role_permissions'
    )
    
    class Meta:
        db_table = 'role_permissions'
        verbose_name = "Permission de rôle"
        verbose_name_plural = "Permissions de rôles"
        unique_together = ['role', 'permission']
        ordering = ['role', 'permission']
    
    def __str__(self):
        return f"{self.role.name} - {self.permission.name} ({self.access_level})"


class UserRole(models.Model):
    """Modèle de liaison entre les utilisateurs et les rôles."""
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='user_roles'
    )
    role = models.ForeignKey(
        Role,
        on_delete=models.CASCADE,
        related_name='users'
    )
    assigned_at = models.DateTimeField(auto_now_add=True)
    assigned_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_roles',
        help_text="Utilisateur qui a assigné ce rôle"
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Indique si l'assignation est active"
    )
    expires_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Date d'expiration du rôle (optionnel)"
    )
    
    class Meta:
        db_table = 'user_roles'
        verbose_name = "Rôle utilisateur"
        verbose_name_plural = "Rôles utilisateurs"
        unique_together = ['user', 'role']
        ordering = ['user', 'role']
    
    def __str__(self):
        return f"{self.user.username} - {self.role.display_name}"
    
    @property
    def is_expired(self):
        """Vérifie si le rôle a expiré."""
        if self.expires_at:
            return timezone.now() > self.expires_at
        return False