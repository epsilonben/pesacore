from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

# Les modèles UserSiteAssignment et UserSiteSession ont été déplacés vers sitesmgmt.models

class AuditLog(models.Model):
    """Modele pour les logs d'audit des assignations"""
    ACTION_CHOICES = [
        ('ASSIGN_SITE', 'Assignation de site'),
        ('REMOVE_SITE', 'Suppression d\'assignation'),
        ('UPDATE_ROLE', 'Modification de role'),
        ('UPDATE_SESSION', 'Modification de session'),
        ('BLOCK_USER', 'Blocage d\'utilisateur'),
        ('UNBLOCK_USER', 'Déblocage d\'utilisateur'),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='audit_logs')
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    target_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='targeted_audit_logs', null=True, blank=True)
    site = models.ForeignKey('sitesmgmt.Site', on_delete=models.CASCADE, null=True, blank=True)
    role = models.ForeignKey('accounts.Role', on_delete=models.CASCADE, null=True, blank=True)
    details = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    user_agent = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        verbose_name = 'Log d\'audit'
        verbose_name_plural = 'Logs d\'audit'
        indexes = [
            models.Index(fields=['user', 'action', 'created_at']),
            models.Index(fields=['target_user', 'created_at']),
        ]
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.created_at}"

class UserSession(models.Model):
    """
    Modele pour la gestion des sessions utilisateur par site.
    """
    SESSION_TYPE_CHOICES = [
        ('permanent', _('Permanent')),
        ('temporaire', _('Temporaire')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='assignment_sessions',
        verbose_name=_('Utilisateur'),
        help_text=_('Utilisateur de la session')
    )
    
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        related_name='user_sessions_new',
        verbose_name=_('Site'),
        help_text=_('Site de la session')
    )
    
    session_type = models.CharField(
        _('Type de session'),
        max_length=20,
        choices=SESSION_TYPE_CHOICES,
        default='temporaire',
        help_text=_('Type de session (permanent ou temporaire)')
    )
    
    max_sessions = models.PositiveIntegerField(
        _('Sessions simultanees max'),
        default=3,
        help_text=_('Nombre maximum de sessions simultanees')
    )
    
    session_timeout = models.PositiveIntegerField(
        _('Timeout session (minutes)'),
        default=480,  # 8 heures
        help_text=_('Timeout de la session en minutes (0 = permanent)')
    )
    
    allowed_hours_start = models.TimeField(
        _('Heure de debut'),
        default='08:00',
        help_text=_('Heure de debut d\'accès')
    )
    
    allowed_hours_end = models.TimeField(
        _('Heure de fin'),
        default='18:00',
        help_text=_('Heure de fin d\'acces')
    )
    
    # Permissions de session (surcharge du role)
    can_read = models.BooleanField(
        _('Lecture'),
        default=True,
        help_text=_('Permission de lecture (surcharge du role)')
    )
    
    can_write = models.BooleanField(
        _('Ecriture'),
        default=None,
        null=True,
        blank=True,
        help_text=_('Permission d\'écriture (surcharge du rôle, null = utiliser le rôle)')
    )
    
    can_delete = models.BooleanField(
        _('Suppression'),
        default=None,
        null=True,
        blank=True,
        help_text=_('Permission de suppression (surcharge du role, null = utiliser le role)')
    )
    
    can_admin = models.BooleanField(
        _('Administration'),
        default=None,
        null=True,
        blank=True,
        help_text=_('Permission d\'administration (surcharge du role, null = utiliser le role)')
    )
    
    # Restrictions
    device_limit = models.PositiveIntegerField(
        _('Limite d\'appareils'),
        default=2,
        help_text=_('Nombre maximum d\'appareils autorises')
    )
    
    concurrent_sessions = models.BooleanField(
        _('Sessions simultanees'),
        default=True,
        help_text=_('Autoriser les sessions simultanees')
    )
    
    ip_whitelist = models.JSONField(
        _('IPs autorisees'),
        default=list,
        blank=True,
        help_text=_('Liste des IPs autorisees (vide = toutes autorisees)')
    )
    
    is_active = models.BooleanField(
        _('Actif'),
        default=True,
        help_text=_('Session active ou non')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='user_sessions_created',
        verbose_name=_('Cree par'),
        help_text=_('Utilisateur qui a cree la session')
    )
    
    created_at = models.DateTimeField(
        _('Cree le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('Mis a jour le'),
        auto_now=True
    )
    
    class Meta:
        verbose_name = _('Session utilisateur')
        verbose_name_plural = _('Sessions utilisateur')
        unique_together = ['user', 'site']
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'site']),
            models.Index(fields=['session_type', 'is_active']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"Session {self.user.username} - {self.site.name} ({self.session_type})"
    
    def get_effective_permission(self, permission_name):
        """
        Obtient la permission effective en combinant role et session.
        """
        # Si la permission de session est definie, l'utiliser
        session_permission = getattr(self, f'can_{permission_name}', None)
        if session_permission is not None:
            return session_permission
        
        # Sinon, utiliser la permission du role
        user_site_assignment = self.user.usersiteassignment_set.filter(site=self.site).first()
        if user_site_assignment and user_site_assignment.role:
            # Ici on pourrait implementer la logique pour recuperer les permissions du role
            # Pour l'instant, retourner une valeur par defaut
            return False
        
        return False
    
    def is_within_allowed_hours(self):
        """
        Verifie si l'heure actuelle est dans la plage autorisee.
        """
        from django.utils import timezone
        now = timezone.now().time()
        return self.allowed_hours_start <= now <= self.allowed_hours_end
    
    def can_start_session(self):
        """
        Verifie si une nouvelle session peut etre demarree.
        """
        if not self.is_active:
            return False
        
        if not self.is_within_allowed_hours():
            return False
        
        # Verifier la limite de sessions simultanees
        active_sessions = self.user.sessions.filter(
            site=self.site,
            is_active=True
        ).count()
        
        return active_sessions < self.max_sessions


class WelcomeEmail(models.Model):
    """
    Modele pour la gestion des emails de bienvenue.
    """
    STATUS_CHOICES = [
        ('PENDING', _('En attente')),
        ('SENT', _('Envoye')),
        ('FAILED', _('Echec')),
    ]
    
    user = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='welcome_emails',
        verbose_name=_('Utilisateur'),
        help_text=_('Utilisateur destinataire')
    )
    
    subject = models.CharField(
        _('Sujet'),
        max_length=200,
        default=_('Bienvenue sur Pesacore'),
        help_text=_('Sujet de l\'email de bienvenue')
    )
    
    template_name = models.CharField(
        _('Template'),
        max_length=100,
        default='welcome_user',
        help_text=_('Nom du template d\'email à utiliser')
    )
    
    context_data = models.JSONField(
        _('Donnees de contexte'),
        default=dict,
        blank=True,
        help_text=_('Donnees contextuelles pour le template')
    )
    
    status = models.CharField(
        _('Statut'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='PENDING',
        help_text=_('Statut de l\'envoi')
    )
    
    sent_at = models.DateTimeField(
        _('Envoye le'),
        null=True,
        blank=True,
        help_text=_('Date et heure d\'envoi')
    )
    
    error_message = models.TextField(
        _('Message d\'erreur'),
        blank=True,
        help_text=_('Message d\'erreur en cas d\'echec')
    )
    
    retry_count = models.PositiveIntegerField(
        _('Nombre de tentatives'),
        default=0,
        help_text=_('Nombre de tentatives d\'envoi')
    )
    
    created_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.CASCADE,
        related_name='welcome_emails_created',
        verbose_name=_('Cree par'),
        help_text=_('Utilisateur qui a créé l\'email de bienvenue')
    )
    
    created_at = models.DateTimeField(
        _('Cree le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('Mis a jour le'),
        auto_now=True
    )
    
    class Meta:
        verbose_name = _('Email de bienvenue')
        verbose_name_plural = _('Emails de bienvenue')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Email de bienvenue pour {self.user.username} - {self.status}"
    
    def mark_as_sent(self):
        """
        Marque l'email comme envoye.
        """
        from django.utils import timezone
        self.status = 'SENT'
        self.sent_at = timezone.now()
        self.save()
    
    def mark_as_failed(self, error_message=""):
        """
        Marque l'email comme echoue.
        """
        self.status = 'FAILED'
        self.error_message = error_message
        self.retry_count += 1
        self.save()
    
    def can_retry(self):
        """
        Verifie si l'email peut etre reessaye.
        """
        return self.status == 'FAILED' and self.retry_count < 3
