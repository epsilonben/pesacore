"""Serializers traçabilité : lots, parcours, stocks lot, transferts, commerce."""
from rest_framework import serializers

from weighing.models import (
    CodeSequenceConfig,
    Invoice,
    Lot,
    LotEvent,
    LotPathRun,
    LotPathRunLot,
    LotPathStepRun,
    Magasin,
    MagasinTransfer,
    MagasinTransferLine,
    SalesDossier,
    SalesDossierLine,
    SalesPathStepRun,
    StockLotMagasin,
    TariffConfig,
    TraceabilityDocument,
    WeighingPathDefinition,
    WeighingPathStepDef,
    WeighingPathStepFieldDef,
    WeighingPathVersion,
)


class CodeSequenceConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = CodeSequenceConfig
        fields = [
            'id', 'entity_type', 'tenant', 'site', 'prefix', 'format_pattern',
            'reset_yearly', 'reset_monthly', 'is_active', 'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']


class LotEventSerializer(serializers.ModelSerializer):
    auteur_nom = serializers.SerializerMethodField()

    class Meta:
        model = LotEvent
        fields = [
            'id', 'type_evenement', 'message', 'metadata',
            'auteur', 'auteur_nom', 'created_at',
        ]
        read_only_fields = fields

    def get_auteur_nom(self, obj) -> str | None:
        if obj.auteur_id:
            return getattr(obj.auteur, 'get_full_name', lambda: '')() or str(obj.auteur)
        return None


class StockLotMagasinSerializer(serializers.ModelSerializer):
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    lot_code = serializers.CharField(source='lot.code', read_only=True)
    produit_nom = serializers.CharField(source='lot.produit.nom', read_only=True, default=None)

    class Meta:
        model = StockLotMagasin
        fields = [
            'id', 'lot', 'lot_code', 'magasin', 'magasin_nom', 'produit_nom',
            'quantite_disponible_kg', 'quantite_reservee_kg', 'quantite_en_transit_kg',
            'updated_at', 'created_at',
        ]
        read_only_fields = ['updated_at', 'created_at']


class TraceabilityDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TraceabilityDocument
        fields = [
            'id', 'owner_type', 'owner_id', 'lot', 'step_run', 'nom',
            'type_document', 'fichier', 'chemin', 'version', 'uploaded_by', 'created_at',
        ]
        read_only_fields = ['uploaded_by', 'created_at']


class LotListSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source='produit.nom', read_only=True, default=None)
    site_nom = serializers.CharField(source='site.name', read_only=True, default=None)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True, default=None)

    class Meta:
        model = Lot
        fields = [
            'id', 'code', 'tenant', 'site', 'site_nom', 'produit', 'produit_nom',
            'fournisseur', 'fournisseur_nom', 'provenance', 'type_operation', 'statut',
            'quantite_initiale_kg', 'quantite_disponible_kg', 'created_at', 'updated_at',
        ]


class LotSerializer(serializers.ModelSerializer):
    events = LotEventSerializer(many=True, read_only=True)
    stocks_magasin = StockLotMagasinSerializer(many=True, read_only=True)
    documents = TraceabilityDocumentSerializer(many=True, read_only=True)
    path_runs = serializers.SerializerMethodField()
    produit_nom = serializers.CharField(source='produit.nom', read_only=True, default=None)
    site_nom = serializers.CharField(source='site.name', read_only=True, default=None)

    class Meta:
        model = Lot
        fields = [
            'id', 'code', 'tenant', 'site', 'site_nom', 'produit', 'produit_nom',
            'fournisseur', 'provenance', 'type_operation', 'statut', 'quantite_initiale_kg',
            'quantite_disponible_kg', 'notes', 'created_by', 'created_at', 'updated_at',
            'events', 'stocks_magasin', 'documents', 'path_runs',
        ]
        read_only_fields = ['code', 'created_by', 'created_at', 'updated_at']

    def get_path_runs(self, obj) -> list:
        runs = obj.path_runs.select_related(
            'path_version', 'path_version__path'
        ).prefetch_related(
            'step_runs', 'step_runs__step_def', 'run_lots', 'run_lots__lot'
        ).order_by('-started_at')
        return LotPathRunSerializer(runs, many=True).data


class LotCreateSerializer(serializers.Serializer):
    tenant_id = serializers.IntegerField(required=False, allow_null=True)
    site_id = serializers.IntegerField(required=False, allow_null=True)
    produit_id = serializers.IntegerField(required=False, allow_null=True)
    fournisseur_id = serializers.IntegerField(required=False, allow_null=True)
    provenance = serializers.CharField(required=False, allow_blank=True, default='')
    notes = serializers.CharField(required=False, allow_blank=True, default='')
    type_operation = serializers.CharField(required=False, allow_blank=True, default='RECEPTION')
    quantite_initiale_kg = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, default=0
    )
    code = serializers.CharField(required=False, allow_blank=True)
    path_id = serializers.UUIDField(required=False, allow_null=True)
    ouverture = serializers.DictField(required=False, default=dict)


class WeighingPathStepFieldDefSerializer(serializers.ModelSerializer):
    class Meta:
        model = WeighingPathStepFieldDef
        fields = [
            'id', 'ordre', 'code', 'label', 'field_type', 'obligatoire',
            'placeholder', 'help_text', 'config', 'default_value', 'is_active',
        ]


class WeighingPathStepDefSerializer(serializers.ModelSerializer):
    fields = WeighingPathStepFieldDefSerializer(many=True, read_only=True)

    class Meta:
        model = WeighingPathStepDef
        fields = [
            'id', 'ordre', 'code', 'nom', 'comportement', 'obligatoire',
            'is_active', 'roles_autorises', 'conditions', 'fields',
        ]


class WeighingPathVersionSerializer(serializers.ModelSerializer):
    steps = WeighingPathStepDefSerializer(many=True, read_only=True)

    class Meta:
        model = WeighingPathVersion
        fields = [
            'id', 'version_number', 'is_published', 'published_at', 'created_at', 'steps',
        ]


class WeighingPathDefinitionSerializer(serializers.ModelSerializer):
    versions = WeighingPathVersionSerializer(many=True, read_only=True)
    latest_version = serializers.SerializerMethodField()

    class Meta:
        model = WeighingPathDefinition
        fields = [
            'id', 'tenant', 'site', 'code', 'nom', 'description', 'type_operation',
            'is_active', 'created_at', 'updated_at', 'versions', 'latest_version',
        ]
        read_only_fields = ['created_at', 'updated_at']

    def get_latest_version(self, obj) -> dict | None:
        v = obj.versions.order_by('-version_number').first()
        return WeighingPathVersionSerializer(v).data if v else None


class PathCreateSerializer(serializers.Serializer):
    tenant_id = serializers.IntegerField(required=False, allow_null=True)
    code = serializers.CharField(max_length=50, required=False, allow_blank=True, default='')
    nom = serializers.CharField(max_length=150)
    description = serializers.CharField(required=False, allow_blank=True, default='')
    type_operation = serializers.CharField(required=False, allow_blank=True, default='RECEPTION')
    site_id = serializers.IntegerField(required=False, allow_null=True)
    steps = serializers.ListField(child=serializers.DictField(), required=False, default=list)


class VersionStepsSerializer(serializers.Serializer):
    steps = serializers.ListField(child=serializers.DictField())


class LotPathStepRunSerializer(serializers.ModelSerializer):
    step_code = serializers.CharField(source='step_def.code', read_only=True)
    step_nom = serializers.CharField(source='step_def.nom', read_only=True)
    comportement = serializers.CharField(source='step_def.comportement', read_only=True)
    ordre = serializers.IntegerField(source='step_def.ordre', read_only=True)
    fields = WeighingPathStepFieldDefSerializer(source='step_def.fields', many=True, read_only=True)

    class Meta:
        model = LotPathStepRun
        fields = [
            'id', 'step_def', 'step_code', 'step_nom', 'comportement', 'ordre',
            'fields', 'statut', 'started_at', 'completed_at', 'operateur', 'observations',
            'pesee', 'poids_tare_kg', 'poids_brut_kg', 'poids_net_kg', 'ordre_pesee',
            'validation_ok', 'validation_by', 'validation_at', 'metadata',
        ]


class LotPathRunLotSerializer(serializers.ModelSerializer):
    lot_code = serializers.CharField(source='lot.code', read_only=True)
    lot_statut = serializers.CharField(source='lot.statut', read_only=True)

    class Meta:
        model = LotPathRunLot
        fields = ['id', 'lot', 'lot_code', 'lot_statut', 'ordre', 'quantite_declaree_kg']


class LotPathRunSerializer(serializers.ModelSerializer):
    step_runs = LotPathStepRunSerializer(many=True, read_only=True)
    run_lots = LotPathRunLotSerializer(many=True, read_only=True)
    path_code = serializers.CharField(source='path_version.path.code', read_only=True)
    path_nom = serializers.CharField(source='path_version.path.nom', read_only=True)
    type_operation = serializers.CharField(
        source='path_version.path.type_operation', read_only=True
    )

    class Meta:
        model = LotPathRun
        fields = [
            'id', 'lot', 'path_version', 'path_code', 'path_nom', 'type_operation', 'statut',
            'current_step_ordre', 'poids_net_final_kg', 'started_at', 'completed_at',
            'started_by', 'step_runs', 'run_lots',
        ]


class CompleteStepSerializer(serializers.Serializer):
    observations = serializers.CharField(required=False, allow_blank=True, default='')
    validation_ok = serializers.BooleanField(required=False, allow_null=True)
    pesee_id = serializers.IntegerField(required=False, allow_null=True)
    skip = serializers.BooleanField(required=False, default=False)
    field_values = serializers.DictField(required=False, default=dict)
    poids_kg = serializers.DecimalField(
        max_digits=12, decimal_places=2, required=False, allow_null=True
    )
    poids_tare_kg = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    poids_brut_kg = serializers.DecimalField(
        max_digits=14, decimal_places=2, required=False, allow_null=True
    )
    ordre_pesee = serializers.CharField(required=False, allow_blank=True, default='')


class MiseEnMagasinSerializer(serializers.Serializer):
    repartition = serializers.ListField(child=serializers.DictField(), min_length=1)
    observations = serializers.CharField(required=False, allow_blank=True, default='')


class MagasinTransferLineSerializer(serializers.ModelSerializer):
    lot_code = serializers.CharField(source='lot.code', read_only=True)

    class Meta:
        model = MagasinTransferLine
        fields = ['id', 'lot', 'lot_code', 'produit', 'quantite_kg']


class MagasinTransferSerializer(serializers.ModelSerializer):
    lignes = MagasinTransferLineSerializer(many=True, read_only=True)
    magasin_source_nom = serializers.CharField(source='magasin_source.nom', read_only=True)
    magasin_destination_nom = serializers.CharField(source='magasin_destination.nom', read_only=True)

    class Meta:
        model = MagasinTransfer
        fields = [
            'id', 'reference', 'tenant', 'magasin_source', 'magasin_source_nom',
            'magasin_destination', 'magasin_destination_nom', 'statut', 'date_transfert',
            'responsable', 'observations', 'created_by', 'created_at', 'updated_at',
            'expedie_at', 'recu_at', 'lignes',
        ]
        read_only_fields = [
            'reference', 'created_by', 'created_at', 'updated_at', 'expedie_at', 'recu_at',
        ]


class TransferCreateSerializer(serializers.Serializer):
    magasin_source_id = serializers.IntegerField()
    magasin_destination_id = serializers.IntegerField()
    observations = serializers.CharField(required=False, allow_blank=True, default='')
    date_transfert = serializers.DateField(required=False)
    lignes = serializers.ListField(child=serializers.DictField(), min_length=1)


class SalesDossierLineSerializer(serializers.ModelSerializer):
    lot_code = serializers.CharField(source='lot.code', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)

    class Meta:
        model = SalesDossierLine
        fields = [
            'id', 'lot', 'lot_code', 'magasin', 'magasin_nom', 'quantite_kg',
            'prix_unitaire', 'montant_ligne', 'mode_tarification_applique', 'tariff_snapshot',
        ]


class SalesPathStepRunSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalesPathStepRun
        fields = [
            'id', 'code', 'nom', 'ordre', 'statut', 'responsable',
            'date_prevue', 'date_realisation', 'commentaires',
        ]


class InvoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice
        fields = [
            'id', 'numero', 'dossier', 'tenant', 'date_facture',
            'montant_ht', 'montant_taxes', 'montant_ttc', 'devise',
            'conditions', 'snapshot', 'created_by', 'created_at',
        ]


class SalesDossierSerializer(serializers.ModelSerializer):
    lignes = SalesDossierLineSerializer(many=True, read_only=True)
    etapes = SalesPathStepRunSerializer(many=True, read_only=True)
    factures = InvoiceSerializer(many=True, read_only=True)
    client_nom = serializers.CharField(source='client.nom', read_only=True, default=None)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True, default=None)

    class Meta:
        model = SalesDossier
        fields = [
            'id', 'numero', 'type_operation', 'tenant', 'site', 'client', 'client_nom',
            'produit', 'produit_nom', 'reference_contrat', 'devise', 'mode_tarification',
            'statut', 'date_ouverture', 'responsable', 'observations',
            'montant_total', 'montant_taxes', 'montant_net',
            'created_by', 'created_at', 'updated_at', 'confirmed_at',
            'lignes', 'etapes', 'factures',
        ]
        read_only_fields = [
            'numero', 'montant_total', 'montant_net', 'created_by',
            'created_at', 'updated_at', 'confirmed_at',
        ]


class SalesDossierCreateSerializer(serializers.Serializer):
    type_operation = serializers.ChoiceField(choices=['VENTE', 'EXPORTATION'])
    client_id = serializers.IntegerField(required=False, allow_null=True)
    produit_id = serializers.IntegerField(required=False, allow_null=True)
    mode_tarification = serializers.ChoiceField(
        choices=['TONNAGE', 'FORFAIT'], required=False, default='TONNAGE'
    )
    reference_contrat = serializers.CharField(required=False, allow_blank=True, default='')
    observations = serializers.CharField(required=False, allow_blank=True, default='')
    lignes = serializers.ListField(child=serializers.DictField(), required=False, default=list)


class SalesLineCreateSerializer(serializers.Serializer):
    lot_id = serializers.UUIDField()
    magasin_id = serializers.IntegerField()
    quantite_kg = serializers.DecimalField(max_digits=14, decimal_places=2)
    prix_unitaire = serializers.DecimalField(max_digits=14, decimal_places=4, required=False, default=0)
    montant_forfait = serializers.DecimalField(max_digits=14, decimal_places=2, required=False, default=0)
    mode_tarification = serializers.ChoiceField(
        choices=['TONNAGE', 'FORFAIT'], required=False
    )


class TariffConfigSerializer(serializers.ModelSerializer):
    produit_nom = serializers.CharField(source='produit.nom', read_only=True, default=None)

    class Meta:
        model = TariffConfig
        fields = [
            'id', 'tenant', 'produit', 'produit_nom', 'mode',
            'prix_unitaire', 'montant_forfait', 'devise', 'is_active',
            'created_at', 'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
