"""
Admin interface for weighing app.
"""
from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from .models import (
          WeighingTicket, Camion, Remorque, Transporteur, 
      Client, Chauffeur, Exportateur, Produit, Conditionnement, Fournisseur,
      Pesee, PeseeSequence, Ticket, Fiche, WeighingWorkflow, WeighingAnalysis, WeighingStep,
      Magasin, Convoyeur, AnalyseQualite, Email, Refoulement, Stock, 
      MouvementStock, Campagne, CampagneEvenement,
      Lot, LotEvent, CodeSequenceConfig, WeighingPathDefinition, WeighingPathVersion,
      WeighingPathStepDef, WeighingPathStepFieldDef, StockLotMagasin, MagasinTransfer,
      SalesDossier, Invoice, TariffConfig,
)


@admin.register(WeighingTicket)
class WeighingTicketAdmin(admin.ModelAdmin):
    """
    Admin interface for WeighingTicket model.
    """
    list_display = [
        'reference', 'product', 'cooperative', 'driver_name', 'truck_plate',
        'status', 'brut_weight', 'tare_weight', 'net_weight', 'site',
        'created_by', 'created_at'
    ]
    
    list_filter = [
        'status', 'site', 'created_at', 'product', 'cooperative'
    ]
    
    search_fields = [
        'reference', 'product', 'cooperative', 'driver_name', 'truck_plate',
        'lot_number', 'notes'
    ]
    
    ordering = ['-created_at']
    
    readonly_fields = ['created_at', 'updated_at', 'net_weight']
    
    fieldsets = (
        (None, {
            'fields': ('reference', 'status', 'product', 'cooperative')
        }),
        (_('Informations du transport'), {
            'fields': ('driver_name', 'truck_plate', 'lot_number')
        }),
        (_('Pesees'), {
            'fields': ('brut_weight', 'tare_weight', 'net_weight')
        }),
        (_('Contexte'), {
            'fields': ('site', 'created_by', 'notes')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def get_queryset(self, request):
        """
        Optimize queryset with select_related.
        """
        return super().get_queryset(request).select_related(
            'site', 'created_by'
        )
    
    def save_model(self, request, obj, form, change):
        """
        Set created_by to current user if not set.
        """
        if not obj.created_by:
            obj.created_by = request.user
        super().save_model(request, obj, form, change)


@admin.register(Camion)
class CamionAdmin(admin.ModelAdmin):
    """
    Admin interface for Camion model.
    """
    list_display = [
        'immatriculation', 'marque', 'modele', 'capacite', 'proprietaire',
        'tare_theorique', 'nombre_passages', 'created_at'
    ]
    
    list_filter = [
        'marque', 'proprietaire', 'created_at'
    ]
    
    search_fields = [
        'immatriculation', 'marque', 'modele', 'proprietaire'
    ]
    
    ordering = ['immatriculation']
    
    readonly_fields = ['created_at', 'updated_at', 'derniere_pesee', 'nombre_passages', 'poids_tare_moyen']
    
    fieldsets = (
        (None, {
            'fields': ('immatriculation', 'marque', 'modele', 'capacite', 'proprietaire')
        }),
        (_('Informations techniques'), {
            'fields': ('tare_theorique', 'derniere_pesee', 'nombre_passages', 'poids_tare_moyen')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Remorque)
class RemorqueAdmin(admin.ModelAdmin):
    """
    Admin interface for Remorque model.
    """
    list_display = [
        'immatriculation', 'marque', 'modele', 'capacite', 'proprietaire',
        'statut', 'camion_associe', 'created_at'
    ]
    
    list_filter = [
        'marque', 'statut', 'proprietaire', 'created_at'
    ]
    
    search_fields = [
        'immatriculation', 'marque', 'modele', 'proprietaire'
    ]
    
    ordering = ['immatriculation']
    
    readonly_fields = ['created_at', 'updated_at', 'volume']
    
    fieldsets = (
        (None, {
            'fields': ('immatriculation', 'marque', 'modele', 'capacite', 'proprietaire')
        }),
        (_('Dimensions'), {
            'fields': ('longueur', 'largeur', 'hauteur', 'volume')
        }),
        (_('Association'), {
            'fields': ('camion_associe', 'statut')
        }),
        (_('Informations additionnelles'), {
            'fields': ('tare_theorique', 'notes')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Transporteur)
class TransporteurAdmin(admin.ModelAdmin):
    """
    Admin interface for Transporteur model.
    """
    list_display = [
        'nom', 'adresse', 'telephone', 'email', 'zone', 'statut', 'created_at'
    ]
    
    list_filter = [
        'zone', 'statut', 'created_at'
    ]
    
    search_fields = [
        'nom', 'adresse', 'telephone', 'email'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'adresse', 'telephone', 'email')
        }),
        (_('Informations complementaires'), {
            'fields': ('zone', 'statut', 'notes')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Chauffeur)
class ChauffeurAdmin(admin.ModelAdmin):
    """
    Admin interface for Chauffeur model.
    """
    list_display = [
        'nom', 'prenom', 'telephone', 'email', 'permis', 'nombre_livraisons', 
        'vehicles_count', 'created_at'
    ]
    
    list_filter = [
        'created_at', 'permis'
    ]
    
    search_fields = [
        'nom', 'prenom', 'permis', 'telephone', 'email'
    ]
    
    ordering = ['nom', 'prenom']
    
    readonly_fields = ['created_at', 'updated_at', 'vehicles_count']
    
    filter_horizontal = ['camions']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'prenom', 'permis', 'telephone', 'email')
        }),
        (_('Informations professionnelles'), {
            'fields': ('nombre_livraisons',)
        }),
        (_('Véhicules associés'), {
            'fields': ('camions', 'vehicles_count'),
            'description': 'Sélectionnez les véhicules que ce chauffeur peut conduire'
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def vehicles_count(self, obj):
        """Afficher le nombre de véhicules associés."""
        return obj.camions.count()
    vehicles_count.short_description = 'Nombre de véhicules'


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    """
    Admin interface for Client model.
    """
    list_display = [
        'nom', 'type', 'adresse', 'telephone', 'email', 'secteur', 'statut', 'created_at'
    ]
    
    list_filter = [
        'type', 'secteur', 'statut', 'created_at'
    ]
    
    search_fields = [
        'nom', 'adresse', 'telephone', 'email'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'type', 'adresse', 'telephone', 'email')
        }),
        (_('Informations complementaires'), {
            'fields': ('secteur', 'statut')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Exportateur)
class ExportateurAdmin(admin.ModelAdmin):
    """
    Admin interface for Exportateur model.
    """
    list_display = [
        'nom', 'type', 'adresse', 'telephone', 'email', 'created_at'
    ]
    
    list_filter = [
        'type', 'created_at'
    ]
    
    search_fields = [
        'nom', 'adresse', 'telephone', 'email'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'type', 'adresse', 'telephone', 'email')
        }),
        (_('Informations complementaires'), {
            'fields': ('pays',)
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Produit)
class ProduitAdmin(admin.ModelAdmin):
    """
    Admin interface for Produit model.
    """
    list_display = [
        'nom', 'type', 'unite', 'categorie', 'conditionnement', 'statut', 'created_at'
    ]
    
    list_filter = [
        'type', 'categorie', 'qualite_requise', 'conditionnement', 'statut', 'created_at'
    ]
    
    search_fields = [
        'nom', 'categorie', 'description'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'type', 'unite', 'categorie', 'statut')
        }),
        (_('Informations complementaires'), {
            'fields': ('qualite_requise', 'prix_unitaire', 'description', 'poids_moyen')
        }),
        (_('Conditionnement'), {
            'fields': ('conditionnement',)
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
            )


@admin.register(Conditionnement)
class ConditionnementAdmin(admin.ModelAdmin):
    """
    Admin interface for Conditionnement model.
    """
    list_display = [
        'nom', 'type', 'capacite', 'unite', 'dimensions', 'statut', 'created_at'
    ]
    
    list_filter = [
        'type', 'unite', 'statut', 'created_at'
    ]
    
    search_fields = [
        'nom', 'dimensions'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'type', 'statut')
        }),
        (_('Specifications'), {
            'fields': ('capacite', 'unite', 'dimensions', 'poids_tare')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Fournisseur)
class FournisseurAdmin(admin.ModelAdmin):
    """
    Admin interface for Fournisseur model.
    """
    list_display = [
        'nom', 'adresse', 'contact', 'email', 'cooperative', 'created_at'
    ]
    
    list_filter = [
        'cooperative', 'created_at'
    ]
    
    search_fields = [
        'nom', 'adresse', 'contact', 'email', 'cooperative'
    ]
    
    ordering = ['nom']
    
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        (None, {
            'fields': ('nom', 'adresse', 'contact', 'email')
        }),
        (_('Informations complementaires'), {
            'fields': ('cooperative', 'certifications')
        }),
        (_('Dates'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )





@admin.register(WeighingWorkflow)
class WeighingWorkflowAdmin(admin.ModelAdmin):
    """Admin pour le modele WeighingWorkflow."""
    list_display = [
        'code', 'type_pesee', 'vehicule', 'produit', 'workflow_status', 
        'current_step', 'gross_weight', 'tare_weight', 'net_weight', 'created_at'
    ]
    list_filter = [
        'workflow_status', 'type_pesee', 'current_step', 'created_at', 
        'gross_weight_user', 'quality_analysis_user', 'tare_weight_user'
    ]
    search_fields = ['code', 'vehicule', 'produit', 'chauffeur', 'observations']
    readonly_fields = ['id', 'code', 'created_at', 'updated_at', 'net_weight']
    fieldsets = [
        ('Informations generales', {
            'fields': ['code', 'tenant_id', 'site_id', 'type_pesee', 'produit']
        }),
        ('Vehicule et transport', {
            'fields': ['vehicule', 'remorque', 'transporteur', 'chauffeur']
        }),
        ('Origine et destination', {
            'fields': ['provenance', 'connaissement', 'destination', 'magasin', 'numero_lot']
        }),
        ('Client/Fournisseur/Exportateur', {
            'fields': ['client', 'fournisseur', 'exportateur', 'numero_transfert', 'sticker']
        }),
        ('Poids', {
            'fields': ['gross_weight', 'tare_weight', 'net_weight']
        }),
        ('Workflow', {
            'fields': ['current_step', 'workflow_status', 'observations']
        }),
        ('Timestamps et audit', {
            'fields': [
                'gross_weight_at', 'gross_weight_user', 'quality_analysis_at', 
                'quality_analysis_user', 'tare_weight_at', 'tare_weight_user',
                'archived_at', 'archived_by', 'created_at', 'updated_at'
            ]
        }),
    ]
    ordering = ['-created_at']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related(
            'gross_weight_user', 'quality_analysis_user', 'tare_weight_user', 'archived_by'
        )


@admin.register(WeighingAnalysis)
class WeighingAnalysisAdmin(admin.ModelAdmin):
    """Admin pour le modele WeighingAnalysis."""
    list_display = [
        'workflow', 'nb_sacs_declares', 'nb_sacs_sains', 'nb_sacs_recond',
        'nb_sacs_humides', 'nb_sacs_dechires', 'quality_score', 'quality_status'
    ]
    list_filter = ['quality_status', 'created_at', 'updated_at']
    search_fields = ['workflow__code', 'observations']
    readonly_fields = ['id', 'quality_score', 'quality_status', 'created_at', 'updated_at']
    fieldsets = [
        ('Workflow', {
            'fields': ['workflow']
        }),
        ('Analyse des sacs', {
            'fields': [
                'nb_sacs_declares', 'nb_sacs_sains', 'nb_sacs_recond',
                'nb_sacs_humides', 'nb_sacs_dechires'
            ]
        }),
        ('Qualite', {
            'fields': ['observations', 'quality_parameters', 'quality_score', 'quality_status']
        }),
        ('Timestamps', {
            'fields': ['created_at', 'updated_at']
        }),
    ]
    ordering = ['-created_at']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related('workflow')


@admin.register(WeighingStep)
class WeighingStepAdmin(admin.ModelAdmin):
    """Admin pour le modele WeighingStep."""
    list_display = [
        'workflow', 'step_number', 'step_name', 'status', 'is_validated',
        'started_at', 'completed_at', 'user'
    ]
    list_filter = ['status', 'step_number', 'is_validated', 'created_at']
    search_fields = ['workflow__code', 'step_name', 'user__username']
    readonly_fields = ['id', 'created_at', 'updated_at']
    fieldsets = [
        ('Workflow', {
            'fields': ['workflow', 'step_number', 'step_name']
        }),
        ('Statut', {
            'fields': ['status', 'is_validated', 'validation_errors']
        }),
        ('Donnees', {
            'fields': ['step_data']
        }),
        ('Timestamps et audit', {
            'fields': ['started_at', 'completed_at', 'user', 'created_at', 'updated_at']
        }),
    ]
    ordering = ['workflow', 'step_number']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related('workflow', 'user')


@admin.register(PeseeSequence)
class PeseeSequenceAdmin(admin.ModelAdmin):
    list_display = ['sequence_type', 'period_key', 'last_value', 'updated_at']
    list_filter = ['sequence_type']
    search_fields = ['period_key']
    readonly_fields = ['updated_at']
    ordering = ['sequence_type', 'period_key']


@admin.register(Pesee)
class PeseeAdmin(admin.ModelAdmin):
    """Admin pour le modele Pesee."""
    list_display = [
        'reference', 'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
        'date_heure', 'get_statut_display', 'get_etape_display', 'type_pesee', 'poids_brut', 
        'poids_tare', 'poids_net', 'camion', 'remorque', 'chauffeur', 'produit', 'pont_bascule', 'magasin', 'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee'
    ]
    list_filter = [
        'statut', 'type_pesee', 'date_heure', 'camion', 'remorque', 'produit', 'pont_bascule', 'magasin', 'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee'
    ]
    search_fields = [
        'reference', 'camion', 'chauffeur', 'produit', 'provenance', 
        'destination', 'numero_lot', 'numero_transfert'
    ]
    readonly_fields = [
        'id', 'date_heure', 'heure_entree', 'poids_net', 'get_etape_display',
        'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
    ]
    fieldsets = [
        ('📋 Informations generales', {
            'fields': [
                'reference',
                'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
                'date_heure', 'statut', 'type_pesee',
            ],
            'description': 'Informations de base de la pesee'
        }),
        ('📍 Etape actuelle', {
            'fields': ['get_etape_display'],
            'description': 'Etape actuelle du traitement de la pesee',
            'classes': ('collapse',)
        }),
        ('⚖️ Poids et mesures', {
            'fields': ['poids_brut', 'poids_tare', 'poids_net'],
            'description': 'Poids enregistres et calcules'
        }),
        ('🚛 Vehicule et transport', {
            'fields': ['camion', 'remorque', 'chauffeur', 'transporteur', 'convoyeur'],
            'description': 'Informations sur le vehicule et le personnel'
        }),
        ('📦 Produit et destination', {
            'fields': ['produit', 'provenance', 'connaissement', 'destination', 'magasin'],
            'description': 'Informations sur le produit et sa destination'
        }),
        ('⚙️ Equipements', {
            'fields': ['pont_bascule'],
            'description': 'Equipements utilises pour la pesee'
        }),
        ('📄 Informations complementaires', {
            'fields': ['numero_lot', 'numero_transfert', 'sticker', 'client', 'fournisseur', 'exportateur'],
            'description': 'Numeros de reference et parties prenantes'
        }),
        ('🔍 Analyse qualite', {
            'fields': [
                'nb_sacs_declares', 'nb_sacs_sains', 'nb_sacs_recond',
                'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes', 'nb_sacs_acceptes',
                'poids_declares', 'poids_acceptes'
            ],
            'description': 'Analyse de la qualite des sacs'
        }),
                    ('👥 Agents responsables', {
                'fields': ['agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee'],
                'description': 'Agents qui ont effectue les pesees'
            }),
            ('⏰ Horaires et observations', {
                'fields': [
                    'heure_entree',
                    'heure_sortie',
                    'date_heure_premiere_pesee',
                    'date_heure_deuxieme_pesee',
                    'duree_totale',
                    'observations',
                    'observations_finales',
                ],
                'description': 'Horaires et observations de la pesee'
            }),
    ]
    ordering = ['-date_heure']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related(
            'camion', 'remorque', 'chauffeur', 'transporteur', 'convoyeur', 'produit', 
            'pont_bascule', 'magasin', 'client', 'fournisseur', 'exportateur', 'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee'
        )
    
    def get_statut_display(self, obj):
        """Afficher le statut avec une couleur."""
        statut_colors = {
            'EN_COURS': '🟡',
            'EN_ATTENTE_TARE': '🟠', 
            'BRUT_ENREGISTRE': '🔵',
            'COMPLETEE': '🟢',
            'ANNULEE': '🔴',
            'REFOULEE': '🔴'
        }
        color = statut_colors.get(obj.statut, '⚪')
        return f"{color} {obj.get_statut_display()}"
    get_statut_display.short_description = 'Statut'
    get_statut_display.admin_order_field = 'statut'
    
    def get_etape_display(self, obj):
        """Afficher l'etape actuelle de la pesee."""
        # Determiner l'etape basee sur le statut et les donnees disponibles
        if obj.statut == 'EN_COURS':
            if obj.poids_brut and not obj.poids_tare:
                return "1️⃣ Pesee brut"
            elif obj.poids_brut and obj.poids_tare:
                return "2️⃣ Analyse qualite"
            else:
                return "1️⃣ Debut"
        elif obj.statut == 'EN_ATTENTE_TARE':
            return "2️⃣ En attente tare"
        elif obj.statut == 'BRUT_ENREGISTRE':
            return "1️⃣ Brut enregistre"
        elif obj.statut == 'COMPLETEE':
            return "✅ Terminee"
        elif obj.statut == 'ANNULEE':
            return "❌ Annulee"
        elif obj.statut == 'REFOULEE':
            return "🚫 Refoulee"
        else:
            return "❓ Inconnue"
    get_etape_display.short_description = 'Etape'
    get_etape_display.admin_order_field = 'statut'


@admin.register(Magasin)
class MagasinAdmin(admin.ModelAdmin):
    """Admin pour le modele Magasin."""
    list_display = [
        'nom', 'code', 'type_magasin', 'capacite_maximale', 'surface', 
        'statut', 'est_operational', 'site', 'created_at'
    ]
    list_filter = [
        'type_magasin', 'statut', 'est_operational', 'site', 'created_at'
    ]
    search_fields = [
        'nom', 'code', 'adresse', 'responsable_nom', 'responsable_email'
    ]
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        ('Informations generales', {
            'fields': ['nom', 'code', 'type_magasin', 'description']
        }),
        ('Localisation', {
            'fields': ['adresse', 'site']
        }),
        ('Capacite', {
            'fields': ['capacite_maximale', 'surface', 'hauteur']
        }),
        ('Responsable', {
            'fields': ['responsable_nom', 'responsable_telephone', 'responsable_email']
        }),
        ('Statut et operationnel', {
            'fields': ['statut', 'est_operational', 'horaires_ouverture']
        }),
        ('Produits et notes', {
            'fields': ['produits_acceptes', 'notes']
        }),
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['nom']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related('site')


@admin.register(Convoyeur)
class ConvoyeurAdmin(admin.ModelAdmin):
    """Admin pour le modele Convoyeur."""
    list_display = [
        'nom_complet', 'numero_identification', 'type_identification', 
        'telephone', 'entreprise', 'statut', 'est_autorise', 'created_at'
    ]
    list_filter = [
        'type_identification', 'statut', 'est_autorise', 'niveau_acces', 'created_at'
    ]
    search_fields = [
        'nom', 'prenom', 'nom_complet', 'numero_identification', 
        'telephone', 'email', 'entreprise'
    ]
    readonly_fields = ['created_at', 'updated_at']
    fieldsets = [
        ('Identite', {
            'fields': ['nom', 'prenom', 'nom_complet', 'numero_identification', 'type_identification']
        }),
        ('Contact', {
            'fields': ['telephone', 'telephone_secondaire', 'email']
        }),
        ('Adresse', {
            'fields': ['adresse', 'ville']
        }),
        ('Professionnel', {
            'fields': ['entreprise', 'fonction', 'numero_badge']
        }),
        ('Statut et autorisations', {
            'fields': ['statut', 'est_autorise', 'niveau_acces', 'zones_autorisees']
        }),
        ('Vehicule et certifications', {
            'fields': ['camion_attache', 'certifications']
        }),
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['nom', 'prenom']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related('camion_attache')


@admin.register(AnalyseQualite)
class AnalyseQualiteAdmin(admin.ModelAdmin):
    """Admin pour le modele AnalyseQualite."""
    list_display = [
        'pesee', 'quality_decision', 'get_quality_score_display', 'moisture', 'proteins', 
        'hectoliter_weight', 'analysed_by', 'analysed_at'
    ]
    list_filter = [
        'quality_decision', 'analysed_at', 'analysed_by'
    ]
    search_fields = [
        'pesee__reference', 'observations', 'analysed_by__username'
    ]
    readonly_fields = ['quality_score', 'analysed_at', 'created_at', 'updated_at']
    fieldsets = [
        ('📊 Pesee associee', {
            'fields': ['pesee'],
            'description': 'Pesee liee a cette analyse qualite'
        }),
        ('🔬 Criteres de qualite', {
            'fields': [
                'moisture', 'proteins', 'quality_numbers', 'refraction_hum', 'refraction_qlt', 'hectoliter_weight', 
                'impurities', 'broken_grains', 'germinated_grains', 'humidite', 'quality_level', 'grainnage', 'quality'
            ],
            'description': 'Mesures des criteres de qualite'
        }),
        ('📋 Decision et score', {
            'fields': ['quality_decision', 'quality_score'],
            'description': 'Decision finale et score calcule'
        }),
        ('📝 Observations', {
            'fields': ['observations'],
            'description': 'Observations sur la qualite'
        }),
        ('👤 Audit', {
            'fields': ['analysed_by', 'analysed_at'],
            'description': 'Qui a effectue l\'analyse et quand'
        }),
        ('📅 Timestamps', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['-analysed_at']
    list_per_page = 25
    
    def get_queryset(self, request):
        """Optimiser les requetes avec select_related."""
        return super().get_queryset(request).select_related(
            'pesee', 'analysed_by'
        )
    
    def get_quality_score_display(self, obj):
        """Afficher le score avec une couleur."""
        if obj.quality_score is None:
            return "❓ Non calcule"
        
        if obj.quality_score >= 80:
            return f"🟢 {obj.quality_score}% (Excellent)"
        elif obj.quality_score >= 60:
            return f"🟡 {obj.quality_score}% (Bon)"
        elif obj.quality_score >= 40:
            return f"🟠 {obj.quality_score}% (Moyen)"
        else:
            return f"🔴 {obj.quality_score}% (Mauvais)"
    get_quality_score_display.short_description = 'Score qualite'
    get_quality_score_display.admin_order_field = 'quality_score'


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    """Admin pour le modele Ticket."""
    list_display = [
        'reference', 'pesee', 'format', 'statut', 'date_generation', 'created_at'
    ]
    list_filter = [
        'format', 'statut', 'date_generation', 'created_at'
    ]
    search_fields = [
        'reference', 'contenu', 'chemin_fichier', 'pesee__reference'
    ]
    readonly_fields = ['created_at', 'updated_at', 'date_generation']
    fieldsets = [
        ('Informations generales', {
            'fields': ['reference', 'pesee', 'format', 'statut']
        }),
        ('Contenu', {
            'fields': ['contenu', 'chemin_fichier']
        }),
        ('Dates', {
            'fields': ['date_generation', 'created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['-created_at']
    list_per_page = 25


@admin.register(Email)
class EmailAdmin(admin.ModelAdmin):
    """Admin pour le modele Email."""
    list_display = [
        'id', 'pesee', 'subject', 'status', 'sent_at', 'created_at'
    ]
    list_filter = ['status', 'created_at', 'sent_at']
    search_fields = ['subject', 'message', 'pesee__reference']
    readonly_fields = ['created_at', 'updated_at', 'sent_at']
    fieldsets = [
        ('Pesee et destinataires', {
            'fields': ['pesee', 'recipients', 'cc', 'bcc']
        }),
        ('Contenu', {
            'fields': ['subject', 'message']
        }),
        ('PDF', {
            'fields': ['pdf_filename', 'pdf_content'],
            'classes': ('collapse',)
        }),
        ('Statut', {
            'fields': ['status', 'sent_at', 'error_message']
        }),
        ('Dates', {
            'fields': ['created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['-created_at']


@admin.register(Refoulement)
class RefoulementAdmin(admin.ModelAdmin):
    """Admin pour le modele Refoulement."""
    list_display = [
        'numero_refoulement', 'pesee', 'agent_refoulement', 'date_refoulement', 'created_at'
    ]
    list_filter = ['date_refoulement', 'created_at', 'agent_refoulement']
    search_fields = ['numero_refoulement', 'pesee__reference', 'observations']
    readonly_fields = ['created_at', 'updated_at', 'date_refoulement']
    fieldsets = [
        ('Informations generales', {
            'fields': ['pesee', 'numero_refoulement']
        }),
        ('Motifs et observations', {
            'fields': ['motifs', 'observations']
        }),
        ('Agent et dates', {
            'fields': ['agent_refoulement', 'date_refoulement', 'created_at', 'updated_at'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['-date_refoulement']


@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    """Admin pour le modele Stock."""
    list_display = [
        'produit', 'magasin', 'stock_actuel', 'quantite_entree', 'quantite_sortie', 
        'stock_minimum', 'date_mise_a_jour'
    ]
    list_filter = ['magasin', 'date_mise_a_jour', 'operateur_mise_a_jour']
    search_fields = ['produit__nom', 'magasin__nom']
    readonly_fields = ['stock_actuel', 'date_mise_a_jour', 'heure_mise_a_jour']
    fieldsets = [
        ('Produit et magasin', {
            'fields': ['produit', 'magasin']
        }),
        ('Quantites', {
            'fields': ['quantite_entree', 'quantite_sortie', 'stock_actuel']
        }),
        ('Seuils', {
            'fields': ['stock_minimum', 'stock_maximum']
        }),
        ('Mise a jour', {
            'fields': ['operateur_mise_a_jour', 'date_mise_a_jour', 'heure_mise_a_jour'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['produit__nom', 'magasin__nom']


@admin.register(MouvementStock)
class MouvementStockAdmin(admin.ModelAdmin):
    """Admin pour le modele MouvementStock."""
    list_display = [
        'reference', 'produit', 'sens', 'quantite', 'magasin_source', 
        'magasin_destination', 'date_mouvement', 'operateur'
    ]
    list_filter = ['sens', 'type_sortie', 'date_mouvement', 'operateur']
    search_fields = ['reference', 'produit__nom', 'observations', 'numero_lot']
    readonly_fields = ['date_mouvement']
    fieldsets = [
        ('Reference et produit', {
            'fields': ['reference', 'produit', 'pesee']
        }),
        ('Magasins', {
            'fields': ['magasin_source', 'magasin_destination']
        }),
        ('Mouvement', {
            'fields': ['sens', 'type_sortie', 'quantite']
        }),
        ('Informations complementaires', {
            'fields': ['observations', 'numero_lot']
        }),
        ('Audit', {
            'fields': ['operateur', 'date_mouvement'],
            'classes': ('collapse',)
        }),
    ]
    ordering = ['-date_mouvement']


class CampagneEvenementInline(admin.TabularInline):
    model = CampagneEvenement
    extra = 0
    readonly_fields = ['type_evenement', 'message', 'auteur', 'created_at', 'metadata']
    can_delete = False


@admin.register(Campagne)
class CampagneAdmin(admin.ModelAdmin):
    list_display = [
        'code', 'nom', 'statut', 'tous_les_sites', 'date_debut_prevue', 'date_fin_prevue',
        'date_ouverture_reelle', 'date_cloture_reelle', 'tenant',
    ]
    list_filter = ['statut', 'tous_les_sites', 'tenant']
    search_fields = ['code', 'nom', 'description']
    filter_horizontal = ['produits', 'sites']
    readonly_fields = ['date_ouverture_reelle', 'date_cloture_reelle', 'created_at', 'updated_at']
    inlines = [CampagneEvenementInline]
    ordering = ['-date_debut_prevue']


class LotEventInline(admin.TabularInline):
    model = LotEvent
    extra = 0
    readonly_fields = ['type_evenement', 'message', 'auteur', 'created_at']
    can_delete = False


@admin.register(Lot)
class LotAdmin(admin.ModelAdmin):
    list_display = ['code', 'statut', 'produit', 'site', 'tenant', 'quantite_disponible_kg', 'created_at']
    list_filter = ['statut', 'tenant', 'site']
    search_fields = ['code', 'provenance']
    inlines = [LotEventInline]
    readonly_fields = ['created_at', 'updated_at']


@admin.register(CodeSequenceConfig)
class CodeSequenceConfigAdmin(admin.ModelAdmin):
    list_display = ['entity_type', 'tenant', 'site', 'prefix', 'format_pattern', 'is_active']
    list_filter = ['entity_type', 'is_active']


class WeighingPathStepFieldInline(admin.TabularInline):
    model = WeighingPathStepFieldDef
    extra = 0


class WeighingPathStepInline(admin.TabularInline):
    model = WeighingPathStepDef
    extra = 0
    show_change_link = True


@admin.register(WeighingPathStepDef)
class WeighingPathStepDefAdmin(admin.ModelAdmin):
    list_display = ['code', 'nom', 'version', 'comportement', 'ordre']
    inlines = [WeighingPathStepFieldInline]


@admin.register(WeighingPathVersion)
class WeighingPathVersionAdmin(admin.ModelAdmin):
    list_display = ['path', 'version_number', 'is_published', 'published_at']
    inlines = [WeighingPathStepInline]


@admin.register(WeighingPathDefinition)
class WeighingPathDefinitionAdmin(admin.ModelAdmin):
    list_display = ['code', 'nom', 'tenant', 'is_active']
    search_fields = ['code', 'nom']


@admin.register(StockLotMagasin)
class StockLotMagasinAdmin(admin.ModelAdmin):
    list_display = ['lot', 'magasin', 'quantite_disponible_kg', 'quantite_reservee_kg', 'quantite_en_transit_kg']
    list_filter = ['magasin']


@admin.register(MagasinTransfer)
class MagasinTransferAdmin(admin.ModelAdmin):
    list_display = ['reference', 'statut', 'magasin_source', 'magasin_destination', 'date_transfert']
    list_filter = ['statut']
    search_fields = ['reference']


@admin.register(SalesDossier)
class SalesDossierAdmin(admin.ModelAdmin):
    list_display = ['numero', 'type_operation', 'statut', 'client', 'montant_net', 'created_at']
    list_filter = ['type_operation', 'statut']
    search_fields = ['numero', 'reference_contrat']


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ['numero', 'dossier', 'montant_ttc', 'date_facture']
    search_fields = ['numero']


@admin.register(TariffConfig)
class TariffConfigAdmin(admin.ModelAdmin):
    list_display = ['tenant', 'produit', 'mode', 'prix_unitaire', 'is_active']
    list_filter = ['mode', 'is_active']
