"""Demandes issues du site public PESACORE."""
import secrets
from django.db import models
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


class AccessRequest(models.Model):
    class RequestType(models.TextChoices):
        PRESENTATION = 'PRESENTATION', _('Demander une présentation')
        ACCESS = 'ACCESS', _('Demander un accès')
        DIGITALIZATION = 'DIGITALIZATION', _('Projet de digitalisation')
        COMMERCIAL = 'COMMERCIAL', _('Informations commerciales')
        CONTACT = 'CONTACT', _('Contact')

    class Status(models.TextChoices):
        NEW = 'NEW', _('Nouvelle demande')
        IN_PROGRESS = 'IN_PROGRESS', _('En cours de traitement')
        CONTACTED = 'CONTACTED', _('Contact établi')
        PRESENTATION_SCHEDULED = 'PRESENTATION_SCHEDULED', _('Présentation programmée')
        ACCESS_PREPARING = 'ACCESS_PREPARING', _('Accès en préparation')
        ACCEPTED = 'ACCEPTED', _('Demande acceptée')
        CLOSED = 'CLOSED', _('Demande clôturée')

    reference = models.CharField(
        _('Référence'),
        max_length=32,
        unique=True,
        db_index=True,
        editable=False,
    )
    status = models.CharField(
        _('Statut'),
        max_length=32,
        choices=Status.choices,
        default=Status.NEW,
        db_index=True,
    )
    request_type = models.CharField(
        _('Type de demande'),
        max_length=32,
        choices=RequestType.choices,
    )

    first_name = models.CharField(_('Prénom'), max_length=120)
    last_name = models.CharField(_('Nom'), max_length=120)
    job_title = models.CharField(_('Fonction'), max_length=180, blank=True)
    email = models.EmailField(_('E-mail'))
    phone = models.CharField(_('Téléphone'), max_length=60, blank=True)
    country = models.CharField(_('Pays'), max_length=120, blank=True)

    company_name = models.CharField(_('Entreprise'), max_length=255, blank=True)
    industry = models.CharField(_('Secteur'), max_length=180, blank=True)
    website = models.URLField(_('Site web'), blank=True)
    company_location = models.CharField(_('Localisation'), max_length=255, blank=True)
    company_size = models.CharField(_('Taille'), max_length=40, blank=True)

    activities = models.JSONField(_('Activités'), default=list, blank=True)
    sites_count = models.CharField(_('Nombre de sites'), max_length=40, blank=True)
    need_description = models.TextField(_('Description / message'))
    subject = models.CharField(_('Objet'), max_length=255, blank=True)

    privacy_accepted = models.BooleanField(_('Consentement'), default=False)
    privacy_accepted_at = models.DateTimeField(_('Consentement le'), null=True, blank=True)

    source_ip = models.GenericIPAddressField(_('IP source'), null=True, blank=True)
    user_agent = models.TextField(_('User-Agent'), blank=True)

    internal_notes = models.TextField(_('Notes internes'), blank=True)
    created_at = models.DateTimeField(_('Reçue le'), auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(_('Mise à jour'), auto_now=True)

    class Meta:
        verbose_name = _('Demande site public')
        verbose_name_plural = _('Demandes site public')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.reference} — {self.email}'

    @staticmethod
    def generate_reference():
        day = timezone.localdate().strftime('%Y%m%d')
        suffix = secrets.token_hex(2).upper()
        return f'PCA-{day}-{suffix}'

    def save(self, *args, **kwargs):
        if not self.reference:
            for _ in range(8):
                candidate = self.generate_reference()
                if not AccessRequest.objects.filter(reference=candidate).exists():
                    self.reference = candidate
                    break
            else:
                self.reference = f'PCA-{timezone.now().strftime("%Y%m%d%H%M%S")}-{secrets.token_hex(2).upper()}'
        if self.privacy_accepted and not self.privacy_accepted_at:
            self.privacy_accepted_at = timezone.now()
        super().save(*args, **kwargs)
