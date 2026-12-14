"""
Modèles de traçabilité PESACORE : lots, workflows multi-étapes, stocks par lot,
transferts, dossiers vente/export, facturation, documents.
"""
from __future__ import annotations

import uuid
from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models, transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _


# ---------------------------------------------------------------------------
# Codification configurable
# ---------------------------------------------------------------------------

class CodeEntityType(models.TextChoices):
    LOT = 'LOT', _('Lot')
    DOSSIER = 'DOSSIER', _('Dossier vente/export')
    FACTURE = 'FACTURE', _('Facture')
    TRANSFERT = 'TRANSFERT', _('Transfert')
    PATH = 'PATH', _('Parcours')


class CodeSequenceConfig(models.Model):
    """
    Configuration de génération de codes (tenant et/ou site).
    Format: tokens {PREFIX} {YYYY} {YY} {MM} {DD} {SEQ} {SEQ:4}
    """
    entity_type = models.CharField(max_length=20, choices=CodeEntityType.choices)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='code_sequence_configs',
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='code_sequence_configs',
        help_text=_('Si renseigné, override la config tenant pour ce site'),
    )
    prefix = models.CharField(max_length=20, default='LOT')
    format_pattern = models.CharField(
        max_length=100,
        default='{PREFIX}-{YYYY}-{SEQ:4}',
        help_text=_('Ex: {PREFIX}-{YYYY}-{SEQ:4} — tokens: PREFIX YYYY YY MM DD SEQ SEQ:N TENANT SITE'),
    )
    reset_yearly = models.BooleanField(default=True)
    reset_monthly = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Configuration de codification')
        verbose_name_plural = _('Configurations de codification')
        constraints = [
            models.UniqueConstraint(
                fields=['entity_type', 'tenant', 'site'],
                name='uniq_code_seq_entity_tenant_site',
            ),
        ]

    def __str__(self):
        scope = self.site.code if self.site_id else 'TENANT'
        return f'{self.entity_type}:{self.tenant_id}:{scope}'


class CodeSequenceCounter(models.Model):
    """Compteur atomique pour une config + période."""
    config = models.ForeignKey(
        CodeSequenceConfig,
        on_delete=models.CASCADE,
        related_name='counters',
    )
    period_key = models.CharField(max_length=20, help_text=_('GLOBAL, YYYY ou YYYY-MM'))
    last_value = models.PositiveIntegerField(default=0)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [['config', 'period_key']]
        indexes = [models.Index(fields=['config', 'period_key'])]

    @classmethod
    def allocate(cls, config: CodeSequenceConfig, when=None, tenant=None, site=None) -> str:
        now = when or timezone.localtime(timezone.now())
        if config.reset_monthly:
            period_key = now.strftime('%Y-%m')
        elif config.reset_yearly:
            period_key = now.strftime('%Y')
        else:
            period_key = 'GLOBAL'

        with transaction.atomic():
            counter, _ = cls.objects.select_for_update().get_or_create(
                config=config,
                period_key=period_key,
                defaults={'last_value': 0},
            )
            counter.last_value += 1
            counter.save(update_fields=['last_value', 'updated_at'])
            seq = counter.last_value

        def _slug(value, fallback='X'):
            raw = (value or fallback).strip().upper().replace(' ', '')
            return ''.join(ch for ch in raw if ch.isalnum() or ch in '-_')[:16] or fallback

        tenant_obj = tenant or getattr(config, 'tenant', None)
        site_obj = site if site is not None else getattr(config, 'site', None)
        tenant_code = _slug(getattr(tenant_obj, 'code', None), 'TEN')
        site_code = _slug(getattr(site_obj, 'code', None), 'ALL')

        pattern = config.format_pattern or '{PREFIX}-{YYYY}-{SEQ:4}'
        import re

        def repl_seq(match):
            width = int(match.group(1) or 0)
            return str(seq).zfill(width) if width else str(seq)

        code = pattern
        code = code.replace('{PREFIX}', config.prefix or '')
        code = code.replace('{TENANT}', tenant_code)
        code = code.replace('{SITE}', site_code)
        code = code.replace('{YYYY}', now.strftime('%Y'))
        code = code.replace('{YY}', now.strftime('%y'))
        code = code.replace('{MM}', now.strftime('%m'))
        code = code.replace('{DD}', now.strftime('%d'))
        code = re.sub(r'\{SEQ(?::(\d+))?\}', repl_seq, code)
        return code


# ---------------------------------------------------------------------------
# Lot
# ---------------------------------------------------------------------------

class StatutLot(models.TextChoices):
    BROUILLON = 'BROUILLON', _('Brouillon')
    OUVERT = 'OUVERT', _('Ouvert')
    EN_PARCOURS = 'EN_PARCOURS', _('En parcours')
    ELIGIBLE_MAGASIN = 'ELIGIBLE_MAGASIN', _('Éligible magasin')
    EN_STOCK = 'EN_STOCK', _('En stock')
    RESERVE = 'RESERVE', _('Réservé')
    CLOTURE = 'CLOTURE', _('Clôturé')
    ANNULE = 'ANNULE', _('Annulé')


class TypeOperation(models.TextChoices):
    RECEPTION = 'RECEPTION', _('Réception')
    TRANSFERT = 'TRANSFERT', _('Transfert')
    EXPEDITION = 'EXPEDITION', _('Expédition')
    VENTE = 'VENTE', _('Vente')
    EXPORT = 'EXPORT', _('Export')


MULTI_LOT_OPERATION_TYPES = frozenset({
    TypeOperation.TRANSFERT,
    TypeOperation.EXPEDITION,
    TypeOperation.VENTE,
    TypeOperation.EXPORT,
})


def type_operation_allows_multi_lots(type_operation: str) -> bool:
    return type_operation in MULTI_LOT_OPERATION_TYPES


class Lot(models.Model):
    """Unité centrale de traçabilité."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(_('Code lot'), max_length=64, db_index=True)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='lots',
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        related_name='lots',
    )
    produit = models.ForeignKey(
        'weighing.Produit',
        on_delete=models.PROTECT,
        related_name='lots',
        null=True,
        blank=True,
    )
    fournisseur = models.ForeignKey(
        'weighing.Fournisseur',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lots',
    )
    provenance = models.CharField(max_length=200, blank=True)
    type_operation = models.CharField(
        max_length=20,
        choices=TypeOperation.choices,
        default=TypeOperation.RECEPTION,
        db_index=True,
    )
    statut = models.CharField(
        max_length=30,
        choices=StatutLot.choices,
        default=StatutLot.OUVERT,
        db_index=True,
    )
    quantite_initiale_kg = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
    )
    quantite_disponible_kg = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
    )
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lots_crees',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Lot')
        verbose_name_plural = _('Lots')
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'code'],
                name='uniq_lot_code_per_tenant',
            ),
        ]
        indexes = [
            models.Index(fields=['tenant', 'site', 'statut']),
            models.Index(fields=['produit']),
        ]

    def __str__(self):
        return self.code


class TypeEvenementLot(models.TextChoices):
    CREATION = 'CREATION', _('Création')
    STATUT = 'STATUT', _('Changement de statut')
    PESEE = 'PESEE', _('Pesée rattachée')
    ETAPE = 'ETAPE', _('Étape parcours')
    STOCK = 'STOCK', _('Mouvement stock')
    TRANSFERT = 'TRANSFERT', _('Transfert')
    VENTE = 'VENTE', _('Vente/export')
    DOCUMENT = 'DOCUMENT', _('Document')
    NOTE = 'NOTE', _('Note')


class LotEvent(models.Model):
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='events')
    type_evenement = models.CharField(max_length=20, choices=TypeEvenementLot.choices)
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lot_events',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']


# ---------------------------------------------------------------------------
# Workflow multi-étapes configurable
# ---------------------------------------------------------------------------

class WeighingPathDefinition(models.Model):
    """Parcours multi-étapes configurable par tenant (optionnellement par site)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='weighing_paths',
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='weighing_paths',
    )
    code = models.CharField(max_length=50)
    nom = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    type_operation = models.CharField(
        max_length=20,
        choices=TypeOperation.choices,
        default=TypeOperation.RECEPTION,
        db_index=True,
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'code'],
                name='uniq_path_code_per_tenant',
            ),
        ]

    def __str__(self):
        return f'{self.code} — {self.nom}'

    @property
    def allows_multi_lots(self) -> bool:
        return type_operation_allows_multi_lots(self.type_operation)


class WeighingPathVersion(models.Model):
    path = models.ForeignKey(
        WeighingPathDefinition,
        on_delete=models.CASCADE,
        related_name='versions',
    )
    version_number = models.PositiveIntegerField(default=1)
    is_published = models.BooleanField(default=False)
    published_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [['path', 'version_number']]
        ordering = ['-version_number']

    def __str__(self):
        return f'{self.path.code} v{self.version_number}'


class StepBehavior(models.TextChoices):
    SUIVI = 'SUIVI', _('Suivi simple')
    PESEE = 'PESEE', _('Pesée requise')
    VALIDATION = 'VALIDATION', _('Validation requise')
    PESEE_VALIDATION = 'PESEE_VALIDATION', _('Pesée + validation')
    DOCUMENTS = 'DOCUMENTS', _('Documents justificatifs')


class WeighingPathStepDef(models.Model):
    version = models.ForeignKey(
        WeighingPathVersion,
        on_delete=models.CASCADE,
        related_name='steps',
    )
    ordre = models.PositiveIntegerField(default=1)
    code = models.CharField(max_length=50)
    nom = models.CharField(max_length=150)
    comportement = models.CharField(
        max_length=30,
        choices=StepBehavior.choices,
        default=StepBehavior.SUIVI,
    )
    obligatoire = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)
    roles_autorises = models.JSONField(
        default=list,
        blank=True,
        help_text=_('Liste de noms de rôles autorisés (vide = tous)'),
    )
    conditions = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['ordre']
        unique_together = [['version', 'code']]


class StepFieldType(models.TextChoices):
    TEXT = 'TEXT', _('Texte')
    NUMBER = 'NUMBER', _('Nombre')
    TEXTAREA = 'TEXTAREA', _('Texte long')
    DATE = 'DATE', _('Date')
    BOOLEAN = 'BOOLEAN', _('Deux options (libellés libres)')
    SELECT = 'SELECT', _('Liste d\'options')
    FILE = 'FILE', _('Fichier')
    REFERENCE = 'REFERENCE', _('Référence métier')


class StepFieldReference(models.TextChoices):
    PRODUIT = 'produit', _('Produit')
    FOURNISSEUR = 'fournisseur', _('Fournisseur')
    CLIENT = 'client', _('Client')
    MAGASIN = 'magasin', _('Magasin')
    CHAUFFEUR = 'chauffeur', _('Chauffeur')
    CAMION = 'camion', _('Véhicule / camion')
    TRANSPORTEUR = 'transporteur', _('Transporteur')
    EXPORTATEUR = 'exportateur', _('Exportateur')
    LOT = 'lot', _('Lot')


class WeighingPathStepFieldDef(models.Model):
    """Champ dynamique configurable sur une étape de parcours."""
    step = models.ForeignKey(
        WeighingPathStepDef,
        on_delete=models.CASCADE,
        related_name='fields',
    )
    ordre = models.PositiveIntegerField(default=1)
    code = models.CharField(max_length=50)
    label = models.CharField(max_length=150)
    field_type = models.CharField(
        max_length=20,
        choices=StepFieldType.choices,
        default=StepFieldType.TEXT,
    )
    obligatoire = models.BooleanField(default=False)
    placeholder = models.CharField(max_length=200, blank=True)
    help_text = models.CharField(max_length=255, blank=True)
    # SELECT/BOOLEAN: {options: [{value, label}]} ;
    # FILE: {accept: '.pdf,image/*', max_size_mb: 10} ;
    # REFERENCE: {entity: 'produit'}
    config = models.JSONField(default=dict, blank=True)
    default_value = models.CharField(max_length=255, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['ordre', 'id']
        unique_together = [['step', 'code']]

    def __str__(self):
        return f'{self.step.code}.{self.code}'


class StatutPathRun(models.TextChoices):
    EN_COURS = 'EN_COURS', _('En cours')
    BLOQUE = 'BLOQUE', _('Bloqué')
    TERMINE = 'TERMINE', _('Terminé')
    ANNULE = 'ANNULE', _('Annulé')


class OrdrePesee(models.TextChoices):
    TARE_PUIS_BRUT = 'TARE_PUIS_BRUT', _('Tare puis brut')
    BRUT_PUIS_TARE = 'BRUT_PUIS_TARE', _('Brut puis tare')


class LotPathRun(models.Model):
    """Exécution d'un parcours versionné (lot principal + lots liés)."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='path_runs')
    path_version = models.ForeignKey(
        WeighingPathVersion,
        on_delete=models.PROTECT,
        related_name='runs',
    )
    statut = models.CharField(
        max_length=20,
        choices=StatutPathRun.choices,
        default=StatutPathRun.EN_COURS,
    )
    current_step_ordre = models.PositiveIntegerField(default=1)
    poids_net_final_kg = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    started_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lot_path_runs',
    )

    class Meta:
        ordering = ['-started_at']


class LotPathRunLot(models.Model):
    """Lots rattachés à une exécution de parcours (multi-lots)."""
    run = models.ForeignKey(LotPathRun, on_delete=models.CASCADE, related_name='run_lots')
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='path_run_links')
    ordre = models.PositiveIntegerField(default=1)
    quantite_declaree_kg = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )

    class Meta:
        ordering = ['ordre', 'id']
        constraints = [
            models.UniqueConstraint(fields=['run', 'lot'], name='uniq_path_run_lot'),
        ]


class StatutStepRun(models.TextChoices):
    PENDING = 'PENDING', _('En attente')
    IN_PROGRESS = 'IN_PROGRESS', _('En cours')
    COMPLETED = 'COMPLETED', _('Terminée')
    REJECTED = 'REJECTED', _('Rejetée')
    SKIPPED = 'SKIPPED', _('Ignorée')


class LotPathStepRun(models.Model):
    run = models.ForeignKey(LotPathRun, on_delete=models.CASCADE, related_name='step_runs')
    step_def = models.ForeignKey(
        WeighingPathStepDef,
        on_delete=models.PROTECT,
        related_name='executions',
    )
    statut = models.CharField(
        max_length=20,
        choices=StatutStepRun.choices,
        default=StatutStepRun.PENDING,
    )
    started_at = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    operateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lot_step_runs',
    )
    observations = models.TextField(blank=True)
    pesee = models.ForeignKey(
        'weighing.Pesee',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lot_step_runs',
    )
    poids_tare_kg = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )
    poids_brut_kg = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )
    poids_net_kg = models.DecimalField(
        max_digits=14, decimal_places=2, null=True, blank=True,
    )
    ordre_pesee = models.CharField(
        max_length=20,
        choices=OrdrePesee.choices,
        blank=True,
        default='',
    )
    validation_ok = models.BooleanField(null=True, blank=True)
    validation_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='lot_step_validations',
    )
    validation_at = models.DateTimeField(null=True, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['step_def__ordre']
        unique_together = [['run', 'step_def']]


# ---------------------------------------------------------------------------
# Documents génériques
# ---------------------------------------------------------------------------

class DocumentOwnerType(models.TextChoices):
    LOT = 'LOT', _('Lot')
    STEP = 'STEP', _('Étape')
    TRANSFERT = 'TRANSFERT', _('Transfert')
    DOSSIER = 'DOSSIER', _('Dossier')
    FACTURE = 'FACTURE', _('Facture')


class TraceabilityDocument(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    owner_type = models.CharField(max_length=20, choices=DocumentOwnerType.choices)
    owner_id = models.CharField(max_length=64, db_index=True)
    lot = models.ForeignKey(
        Lot,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='documents',
    )
    step_run = models.ForeignKey(
        LotPathStepRun,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='documents',
    )
    nom = models.CharField(max_length=255)
    type_document = models.CharField(max_length=80, blank=True)
    fichier = models.FileField(upload_to='traceability/%Y/%m/', blank=True)
    chemin = models.CharField(max_length=500, blank=True)
    version = models.PositiveIntegerField(default=1)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='traceability_documents',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['owner_type', 'owner_id']),
        ]


# ---------------------------------------------------------------------------
# Stock par lot × magasin
# ---------------------------------------------------------------------------

class StockLotMagasin(models.Model):
    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='stocks_magasin')
    magasin = models.ForeignKey(
        'weighing.Magasin',
        on_delete=models.CASCADE,
        related_name='stocks_lot',
    )
    quantite_disponible_kg = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
    )
    quantite_reservee_kg = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
    )
    quantite_en_transit_kg = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
        validators=[MinValueValidator(Decimal('0'))],
    )
    updated_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [['lot', 'magasin']]
        verbose_name = _('Stock lot/magasin')
        verbose_name_plural = _('Stocks lot/magasin')

    def __str__(self):
        return f'{self.lot.code} @ {self.magasin_id}: {self.quantite_disponible_kg} kg'


# ---------------------------------------------------------------------------
# Transferts
# ---------------------------------------------------------------------------

class StatutTransfert(models.TextChoices):
    BROUILLON = 'BROUILLON', _('Brouillon')
    VALIDE = 'VALIDE', _('Validé')
    EXPEDIE = 'EXPEDIE', _('Expédié')
    RECU = 'RECU', _('Reçu')
    CONFIRME = 'CONFIRME', _('Confirmé')
    ANNULE = 'ANNULE', _('Annulé')


class MagasinTransfer(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference = models.CharField(max_length=64, unique=True)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='magasin_transfers',
    )
    magasin_source = models.ForeignKey(
        'weighing.Magasin',
        on_delete=models.PROTECT,
        related_name='transferts_sortie',
    )
    magasin_destination = models.ForeignKey(
        'weighing.Magasin',
        on_delete=models.PROTECT,
        related_name='transferts_entree',
    )
    statut = models.CharField(
        max_length=20,
        choices=StatutTransfert.choices,
        default=StatutTransfert.BROUILLON,
    )
    date_transfert = models.DateField(default=timezone.localdate)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transferts_responsable',
    )
    observations = models.TextField(blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transferts_crees',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    expedie_at = models.DateTimeField(null=True, blank=True)
    recu_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = _('Transfert magasin')
        verbose_name_plural = _('Transferts magasin')


class MagasinTransferLine(models.Model):
    transfer = models.ForeignKey(
        MagasinTransfer,
        on_delete=models.CASCADE,
        related_name='lignes',
    )
    lot = models.ForeignKey(Lot, on_delete=models.PROTECT, related_name='transfer_lines')
    produit = models.ForeignKey(
        'weighing.Produit',
        on_delete=models.PROTECT,
        related_name='transfer_lines',
        null=True,
        blank=True,
    )
    quantite_kg = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )

    class Meta:
        unique_together = [['transfer', 'lot']]


# ---------------------------------------------------------------------------
# Ventes / Exportations
# ---------------------------------------------------------------------------

class TypeDossierCommercial(models.TextChoices):
    VENTE = 'VENTE', _('Vente')
    EXPORTATION = 'EXPORTATION', _('Exportation')


class StatutDossierCommercial(models.TextChoices):
    BROUILLON = 'BROUILLON', _('Brouillon')
    EN_ATTENTE = 'EN_ATTENTE', _('En attente de validation')
    VALIDE = 'VALIDE', _('Validé')
    EN_COURS = 'EN_COURS', _('En cours d\'exécution')
    PARTIEL = 'PARTIEL', _('Partiellement exécuté')
    CONFIRME = 'CONFIRME', _('Confirmé')
    ANNULE = 'ANNULE', _('Annulé')


class ModeTarification(models.TextChoices):
    TONNAGE = 'TONNAGE', _('Au tonnage')
    FORFAIT = 'FORFAIT', _('Forfaitaire')


class TariffConfig(models.Model):
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='tariff_configs',
    )
    produit = models.ForeignKey(
        'weighing.Produit',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='tariff_configs',
    )
    mode = models.CharField(max_length=20, choices=ModeTarification.choices)
    prix_unitaire = models.DecimalField(
        max_digits=14, decimal_places=4, default=Decimal('0'),
        help_text=_('Prix / tonne si TONNAGE'),
    )
    montant_forfait = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal('0'),
    )
    devise = models.CharField(max_length=8, default='XOF')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']


class SalesDossier(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero = models.CharField(max_length=64, db_index=True)
    type_operation = models.CharField(max_length=20, choices=TypeDossierCommercial.choices)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='sales_dossiers',
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        related_name='sales_dossiers',
    )
    client = models.ForeignKey(
        'weighing.Client',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='sales_dossiers',
    )
    produit = models.ForeignKey(
        'weighing.Produit',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='sales_dossiers',
    )
    reference_contrat = models.CharField(max_length=120, blank=True)
    devise = models.CharField(max_length=8, default='XOF')
    mode_tarification = models.CharField(
        max_length=20,
        choices=ModeTarification.choices,
        default=ModeTarification.TONNAGE,
    )
    statut = models.CharField(
        max_length=20,
        choices=StatutDossierCommercial.choices,
        default=StatutDossierCommercial.BROUILLON,
    )
    date_ouverture = models.DateField(default=timezone.localdate)
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sales_dossiers_responsable',
    )
    observations = models.TextField(blank=True)
    montant_total = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    montant_taxes = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    montant_net = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sales_dossiers_crees',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    confirmed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'numero'],
                name='uniq_sales_dossier_numero_tenant',
            ),
        ]


class SalesDossierLine(models.Model):
    dossier = models.ForeignKey(
        SalesDossier,
        on_delete=models.CASCADE,
        related_name='lignes',
    )
    lot = models.ForeignKey(Lot, on_delete=models.PROTECT, related_name='sales_lines')
    magasin = models.ForeignKey(
        'weighing.Magasin',
        on_delete=models.PROTECT,
        related_name='sales_lines',
    )
    quantite_kg = models.DecimalField(
        max_digits=14, decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    prix_unitaire = models.DecimalField(max_digits=14, decimal_places=4, default=Decimal('0'))
    montant_ligne = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    # Snapshot tarifaire
    mode_tarification_applique = models.CharField(
        max_length=20,
        choices=ModeTarification.choices,
        default=ModeTarification.TONNAGE,
    )
    tariff_snapshot = models.JSONField(default=dict, blank=True)

    class Meta:
        unique_together = [['dossier', 'lot', 'magasin']]


class SalesPathStepRun(models.Model):
    """Étapes documentaires / logistiques manuelles (procédure export)."""
    dossier = models.ForeignKey(
        SalesDossier,
        on_delete=models.CASCADE,
        related_name='etapes',
    )
    code = models.CharField(max_length=50)
    nom = models.CharField(max_length=150)
    ordre = models.PositiveIntegerField(default=1)
    statut = models.CharField(
        max_length=20,
        choices=StatutStepRun.choices,
        default=StatutStepRun.PENDING,
    )
    responsable = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sales_steps',
    )
    date_prevue = models.DateField(null=True, blank=True)
    date_realisation = models.DateField(null=True, blank=True)
    commentaires = models.TextField(blank=True)

    class Meta:
        ordering = ['ordre']
        unique_together = [['dossier', 'code']]


class Invoice(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    numero = models.CharField(max_length=64, db_index=True)
    dossier = models.ForeignKey(
        SalesDossier,
        on_delete=models.CASCADE,
        related_name='factures',
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        related_name='invoices',
    )
    date_facture = models.DateField(default=timezone.localdate)
    montant_ht = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    montant_taxes = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    montant_ttc = models.DecimalField(max_digits=16, decimal_places=2, default=Decimal('0'))
    devise = models.CharField(max_length=8, default='XOF')
    conditions = models.TextField(blank=True)
    snapshot = models.JSONField(default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invoices_creees',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'numero'],
                name='uniq_invoice_numero_tenant',
            ),
        ]


# Étapes export par défaut (procédure manuelle KKO)
DEFAULT_EXPORT_STEPS = [
    ('INSTRUCTION', 'Instruction acheteur'),
    ('OT', 'Ordre de transit'),
    ('BOOKING', 'Booking'),
    ('CONTENEUR', 'Choix du conteneur'),
    ('BV', 'Bulletin de vérification'),
    ('FORMULE_EXPORT', "Formule d'exportation"),
    ('CCC', 'Validation CCC'),
    ('PHYTO', 'Formalités phytosanitaires'),
    ('GUICHET', 'Guichet unique'),
    ('MISE_A_QUAI', 'Transfert et mise à quai'),
    ('POSITIONNEMENT', 'Positionnement des conteneurs'),
    ('EMPOTAGE', 'Empotage'),
    ('RELEVAGE', 'Relevage'),
    ('TICKET_PESEE', 'Ticket de pesée'),
    ('BAE', 'Bon à embarquer'),
    ('EMBARQUEMENT', 'Embarquement'),
]
