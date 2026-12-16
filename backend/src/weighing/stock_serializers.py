"""
Serializers pour la gestion des stocks.
"""
from rest_framework import serializers
from .models import Stock, MouvementStock, Pesee, StatutPesee
from django.utils.translation import gettext_lazy as _


class PeseeCompleteSerializer(serializers.ModelSerializer):
    """Serializer pour les pesées complètes à mettre en stock."""
    
    # Relations simples
    produit = serializers.SerializerMethodField()
    camion = serializers.SerializerMethodField()
    fournisseur = serializers.SerializerMethodField()
    magasin = serializers.SerializerMethodField()
    
    class Meta:
        model = Pesee
        fields = [
            'id', 'reference', 'date_heure', 'poids_net', 'type_pesee',
            'numero_lot', 'numero_transfert', 'produit', 'camion', 
            'fournisseur', 'magasin'
        ]
    
    def get_produit(self, obj) -> dict | None:
        if obj.produit:
            return {
                'id': obj.produit.id,
                'nom': obj.produit.nom,
                'code': obj.produit.code
            }
        return None
    
    def get_camion(self, obj) -> dict | None:
        if obj.camion:
            return {
                'id': obj.camion.id,
                'immatriculation': obj.camion.immatriculation
            }
        return None
    
    def get_fournisseur(self, obj) -> dict | None:
        if obj.fournisseur:
            return {
                'id': obj.fournisseur.id,
                'nom': obj.fournisseur.nom
            }
        return None
    
    def get_magasin(self, obj) -> dict | None:
        if obj.magasin:
            return {
                'id': obj.magasin.id,
                'nom': obj.magasin.nom,
                'code': obj.magasin.code
            }
        return None


class StockSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Stock."""
    
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_type = serializers.CharField(source='produit.type', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    magasin_code = serializers.CharField(source='magasin.code', read_only=True)
    operateur_nom = serializers.CharField(source='operateur_mise_a_jour.get_full_name', read_only=True)
    niveau_stock = serializers.CharField(read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    # Explicitement définir les champs de seuils pour gérer null correctement
    stock_minimum = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        allow_null=True
    )
    stock_maximum = serializers.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        allow_null=True
    )
    
    class Meta:
        model = Stock
        fields = [
            'id', 'produit', 'produit_nom', 'produit_type', 'magasin', 'magasin_nom', 'magasin_code',
            'quantite_entree', 'quantite_sortie', 'stock_actuel', 'stock_minimum', 'stock_maximum',
            'niveau_stock', 'statut', 'statut_display', 'date_mise_a_jour', 'heure_mise_a_jour',
            'operateur_mise_a_jour', 'operateur_nom', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'stock_actuel', 'date_mise_a_jour', 'heure_mise_a_jour', 'created_at', 'updated_at']


class StockListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des stocks."""
    
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    niveau_stock = serializers.CharField(read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Stock
        fields = [
            'id', 'produit', 'produit_nom', 'magasin', 'magasin_nom', 'stock_actuel', 'stock_minimum', 'stock_maximum',
            'niveau_stock', 'statut_display', 'date_mise_a_jour'
        ]


class MouvementStockSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle MouvementStock."""
    
    # Informations du produit (complètes)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_type = serializers.CharField(source='produit.type', read_only=True)
    produit_type_display = serializers.CharField(source='produit.get_type_display', read_only=True)
    produit_unite = serializers.CharField(source='produit.unite', read_only=True)
    produit_categorie = serializers.CharField(source='produit.categorie', read_only=True)
    produit_description = serializers.CharField(source='produit.description', read_only=True)
    produit_poids_moyen = serializers.DecimalField(source='produit.poids_moyen', max_digits=10, decimal_places=2, read_only=True)
    produit_statut = serializers.CharField(source='produit.statut', read_only=True)
    produit_statut_display = serializers.CharField(source='produit.get_statut_display', read_only=True)
    
    # Informations de la pesée
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    pesee_date_heure = serializers.DateTimeField(source='pesee.date_heure', read_only=True)
    pesee_poids_net = serializers.DecimalField(source='pesee.poids_net', max_digits=12, decimal_places=2, read_only=True)
    
    # Informations du camion (via la pesée)
    camion_immatriculation = serializers.CharField(source='pesee.camion.immatriculation', read_only=True)
    camion_marque = serializers.CharField(source='pesee.camion.marque', read_only=True)
    camion_modele = serializers.CharField(source='pesee.camion.modele', read_only=True)
    
    # Informations du chauffeur (via la pesée)
    chauffeur_nom = serializers.CharField(source='pesee.chauffeur.nom', read_only=True)
    chauffeur_prenom = serializers.CharField(source='pesee.chauffeur.prenom', read_only=True)
    chauffeur_telephone = serializers.CharField(source='pesee.chauffeur.telephone', read_only=True)
    
    # Informations du fournisseur (via la pesée)
    fournisseur_nom = serializers.CharField(source='pesee.fournisseur.nom', read_only=True)
    fournisseur_adresse = serializers.CharField(source='pesee.fournisseur.adresse', read_only=True)
    fournisseur_contact = serializers.CharField(source='pesee.fournisseur.contact', read_only=True)
    
    # Informations du client (via la pesée)
    client_nom = serializers.CharField(source='pesee.client.nom', read_only=True)
    client_adresse = serializers.CharField(source='pesee.client.adresse', read_only=True)
    client_telephone = serializers.CharField(source='pesee.client.telephone', read_only=True)
    
    # Informations de l'exportateur (via la pesée)
    exportateur_nom = serializers.CharField(source='pesee.exportateur.nom', read_only=True)
    exportateur_adresse = serializers.CharField(source='pesee.exportateur.adresse', read_only=True)
    exportateur_telephone = serializers.CharField(source='pesee.exportateur.telephone', read_only=True)
    
    # Informations des magasins
    magasin_source_nom = serializers.CharField(source='magasin_source.nom', read_only=True)
    magasin_source_type = serializers.CharField(source='magasin_source.type_magasin', read_only=True)
    magasin_destination_nom = serializers.CharField(source='magasin_destination.nom', read_only=True)
    magasin_destination_type = serializers.CharField(source='magasin_destination.type_magasin', read_only=True)
    
    # Informations de l'opérateur
    operateur_nom = serializers.SerializerMethodField()
    operateur_email = serializers.EmailField(source='operateur.email', read_only=True)
    
    # Affichage des choix
    sens_display = serializers.CharField(source='get_sens_display', read_only=True)
    type_sortie_display = serializers.CharField(source='get_type_sortie_display', read_only=True)
    date_mouvement_display = serializers.SerializerMethodField()
    
    class Meta:
        model = MouvementStock
        fields = [
            # Champs de base
            'id', 'reference', 'sens', 'sens_display', 'type_sortie', 'type_sortie_display', 
            'quantite', 'date_mouvement', 'date_mouvement_display', 'observations', 
            'numero_lot', 'numero_transfert', 'created_at', 'updated_at',
            
            # Relations (IDs)
            'produit', 'pesee', 'magasin_source', 'magasin_destination', 'operateur',
            
            # Informations complètes du produit
            'produit_nom', 'produit_type', 'produit_type_display', 'produit_unite', 
            'produit_categorie', 'produit_description', 'produit_poids_moyen', 
            'produit_statut', 'produit_statut_display',
            
            # Informations complètes de la pesée
            'pesee_reference', 'pesee_date_heure', 'pesee_poids_net',
            
            # Informations complètes du camion
            'camion_immatriculation', 'camion_marque', 'camion_modele',
            
            # Informations complètes du chauffeur
            'chauffeur_nom', 'chauffeur_prenom', 'chauffeur_telephone',
            
            # Informations complètes du fournisseur
            'fournisseur_nom', 'fournisseur_adresse', 'fournisseur_contact',
            
            # Informations complètes du client
            'client_nom', 'client_adresse', 'client_telephone',
            
            # Informations complètes de l'exportateur
            'exportateur_nom', 'exportateur_adresse', 'exportateur_telephone',
            
            # Informations complètes des magasins
            'magasin_source_nom', 'magasin_source_type', 
            'magasin_destination_nom', 'magasin_destination_type',
            
            # Informations complètes de l'opérateur
            'operateur_nom', 'operateur_email'
        ]
        read_only_fields = ['id', 'reference', 'date_mouvement', 'created_at', 'updated_at']
    
    def get_operateur_nom(self, obj) -> str | None:
        """Retourne le nom de l'opérateur de manière sécurisée."""
        if obj.operateur:
            # Essayer d'abord get_full_name, puis username si pas de nom complet
            full_name = obj.operateur.get_full_name()
            if full_name and full_name.strip():
                return full_name
            return obj.operateur.username
        return None
    
    def get_date_mouvement_display(self, obj) -> str | None:
        """Retourne la date du mouvement formatée."""
        if obj.date_mouvement:
            return obj.date_mouvement.strftime('%d/%m/%Y %H:%M')
        return None


class MouvementStockListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des mouvements de stock."""
    
    # Informations essentielles du produit
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_type_display = serializers.CharField(source='produit.get_type_display', read_only=True)
    produit_categorie = serializers.CharField(source='produit.categorie', read_only=True)
    
    # Informations essentielles de la pesée
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    pesee_poids_net = serializers.DecimalField(source='pesee.poids_net', max_digits=12, decimal_places=2, read_only=True)
    
    # Informations essentielles des magasins
    magasin_source_nom = serializers.CharField(source='magasin_source.nom', read_only=True)
    magasin_destination_nom = serializers.CharField(source='magasin_destination.nom', read_only=True)
    
    # Informations essentielles de l'opérateur
    operateur_nom = serializers.SerializerMethodField()
    
    # Affichage des choix
    sens_display = serializers.CharField(source='get_sens_display', read_only=True)
    type_sortie_display = serializers.CharField(source='get_type_sortie_display', read_only=True)
    date_mouvement_display = serializers.SerializerMethodField()
    
    class Meta:
        model = MouvementStock
        fields = [
            'id', 'reference', 
            'produit_nom', 'produit_type_display', 'produit_categorie',
            'pesee_reference', 'pesee_poids_net',
            'magasin_source_nom', 'magasin_destination_nom', 
            'sens_display', 'type_sortie_display', 'quantite',
            'date_mouvement_display', 'operateur_nom'
        ]
    
    def get_operateur_nom(self, obj) -> str | None:
        """Retourne le nom de l'opérateur de manière sécurisée."""
        if obj.operateur:
            # Essayer d'abord get_full_name, puis username si pas de nom complet
            full_name = obj.operateur.get_full_name()
            if full_name and full_name.strip():
                return full_name
            return obj.operateur.username
        return None
    
    def get_date_mouvement_display(self, obj) -> str | None:
        """Retourne la date du mouvement formatée."""
        if obj.date_mouvement:
            return obj.date_mouvement.strftime('%d/%m/%Y %H:%M')
        return None


class MiseEnStockSerializer(serializers.Serializer):
    """Serializer pour la mise en stock de pesées."""
    
    pesees = serializers.ListField(
        child=serializers.IntegerField(),
        help_text="Liste des IDs des pesées à mettre en stock"
    )
    magasin_destination = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text="ID du magasin de destination (pour réceptions et transferts)"
    )
    magasin_source = serializers.IntegerField(
        required=False,
        allow_null=True,
        help_text="ID du magasin source (pour sorties et transferts)"
    )
    type_sortie = serializers.ChoiceField(
        choices=MouvementStock.TYPE_SORTIE_CHOICES,
        required=False,
        allow_null=True,
        help_text="Type de sortie (pour les sorties)"
    )
    observations = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text="Observations sur la mise en stock"
    )
    
    def validate(self, data):
        """Valider les données de mise en stock."""
        pesees = data.get('pesees', [])
        magasin_destination = data.get('magasin_destination')
        magasin_source = data.get('magasin_source')
        type_sortie = data.get('type_sortie')
        
        if not pesees:
            raise serializers.ValidationError("Aucune pesée sélectionnée.")
        
        # Vérifier que les pesées existent et sont complètes
        pesees_obj = Pesee.objects.filter(id__in=pesees, statut=StatutPesee.COMPLETEE)
        if pesees_obj.count() != len(pesees):
            raise serializers.ValidationError("Certaines pesées ne sont pas complètes ou n'existent pas.")
        
        # Vérifier que les pesées ne sont pas déjà en stock
        pesees_deja_en_stock = pesees_obj.filter(en_stock=True)
        if pesees_deja_en_stock.exists():
            references = [p.reference for p in pesees_deja_en_stock]
            raise serializers.ValidationError(f"Les pesées suivantes sont déjà en stock: {', '.join(references)}")
        
        # Validation selon le type de pesée
        for pesee in pesees_obj:
            if pesee.type_pesee == 'reception':
                if not magasin_destination:
                    raise serializers.ValidationError("Un magasin de destination est requis pour les réceptions.")
            elif pesee.type_pesee == 'expedition':
                if not magasin_source:
                    raise serializers.ValidationError("Un magasin source est requis pour les expéditions.")
                if not type_sortie:
                    raise serializers.ValidationError("Un type de sortie est requis pour les expéditions.")
            elif pesee.type_pesee == 'transfert':
                if not magasin_source or not magasin_destination:
                    raise serializers.ValidationError("Un magasin source et un magasin de destination sont requis pour les transferts.")
        
        return data


class PeseeCompleteSerializer(serializers.ModelSerializer):
    """Serializer pour les pesées complètes (pour la page de stocks)."""
    
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    produit_type = serializers.CharField(source='produit.type', read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    camion_immatriculation = serializers.CharField(source='camion.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.nom_complet', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    date_heure_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Pesee
        fields = [
            'id', 'reference', 'produit', 'produit_nom', 'produit_type', 'fournisseur_nom',
            'camion_immatriculation', 'chauffeur_nom', 'magasin_nom', 'poids_net',
            'statut', 'statut_display', 'type_pesee', 'type_pesee_display',
            'date_heure', 'date_heure_display', 'en_stock', 'date_mise_en_stock'
        ]
        read_only_fields = ['id', 'reference', 'statut', 'en_stock', 'date_mise_en_stock']
    
    def get_date_heure_display(self, obj) -> str | None:
        """Retourne la date et heure formatées."""
        if obj.date_heure:
            return obj.date_heure.strftime('%d/%m/%Y %H:%M')
        return None
