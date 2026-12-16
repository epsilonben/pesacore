"""
Serializers for weighing app.
"""
import logging
from rest_framework import serializers
from .models import (
    WeighingTicket, Camion, Chauffeur, Produit, Conditionnement, Fournisseur, 
    Pesee, Ticket, StatutPesee, TypeProduit, 
    RôleAgent, StatutPont, Remorque, Client, Exportateur, 
    Transporteur, Fiche, WeighingWorkflow, WeighingAnalysis, WeighingStep,
    Magasin, Convoyeur, AnalyseQualite, Email, Refoulement, Stock, MouvementStock,
    AutocompleteValue, Campagne, CampagneEvenement, StatutCampagne,
)
from sitesmgmt.models import Site as SiteMgmt, Tenant as TenantMgmt
from django.core.validators import MinValueValidator
from django.utils.translation import gettext_lazy as _
from django.utils import timezone

logger = logging.getLogger(__name__)


def attach_global_sequence_to_reference(data):
    """Affiche PES-AAMMJJ-HHMM-RR-{sequence_globale} (ex. PES-260131-1549-68-4)."""
    if not isinstance(data, dict):
        return data
    ref = (data.get('reference') or '').strip().replace(' - ', '-').replace(' ', '')
    seq = data.get('sequence_generale')
    if not ref:
        return data
    parts = [part for part in str(ref).split('-') if part]
    if len(parts) >= 5:
        data['reference'] = '-'.join(parts)
        return data
    if seq is None or seq == '':
        data['reference'] = ref
        return data
    data['reference'] = f"{ref}-{int(seq)}"
    return data


# Serialiseurs pour les nouveaux modeles
class ConditionnementSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Conditionnement."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    unite_display = serializers.CharField(source='get_unite_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    volume_calcule = serializers.SerializerMethodField()
    
    class Meta:
        model = Conditionnement
        fields = [
            'id', 'nom', 'type', 'type_display', 'capacite', 'unite', 'unite_display',
            'dimensions', 'poids_tare', 'statut', 'statut_display', 'volume_calcule',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_volume_calcule(self, obj) -> float | None:
        """Retourner le volume calcule du conditionnement."""
        return obj.calculer_volume()


class ConditionnementListSerializer(serializers.ModelSerializer):
    """Serialiseur de liste pour le modele Conditionnement."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    unite_display = serializers.CharField(source='get_unite_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    volume_calcule = serializers.SerializerMethodField()
    
    class Meta:
        model = Conditionnement
        fields = [
            'id', 'nom', 'type', 'type_display', 'capacite', 'unite', 'unite_display',
            'dimensions', 'poids_tare', 'statut', 'statut_display', 'volume_calcule',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_volume_calcule(self, obj) -> float | None:
        """Retourner le volume calcule du conditionnement."""
        return obj.calculer_volume()


class ProduitSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Produit."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    conditionnement_info = ConditionnementSerializer(source='conditionnement', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Produit
        fields = [
            'id', 'code', 'nom', 'type', 'type_display', 'unite', 'qualite_requise',
            'prix_unitaire', 'categorie', 'description', 'poids_moyen',
            'conditionnement', 'conditionnement_info', 'statut', 'statut_display',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProduitListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les produits."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    conditionnement_info = ConditionnementSerializer(source='conditionnement', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Produit
        fields = [
            'id', 'code', 'nom', 'type', 'type_display', 'unite', 'qualite_requise',
            'description', 'categorie', 'prix_unitaire', 'poids_moyen', 
            'conditionnement', 'conditionnement_info', 'statut', 'statut_display',
            'created_at', 'updated_at'
        ]


class RemorqueSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Remorque."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    volume_calcule = serializers.SerializerMethodField()
    camion_associe_info = serializers.SerializerMethodField()
    
    # Convertir les DecimalField en float pour le frontend
    capacite = serializers.SerializerMethodField()
    tare_theorique = serializers.SerializerMethodField()
    
    class Meta:
        model = Remorque
        fields = [
            'id', 'immatriculation', 'marque', 'modele', 'capacite', 'proprietaire',
            'longueur', 'largeur', 'hauteur', 'tare_theorique', 'volume', 'volume_calcule',
            'statut', 'statut_display', 'notes', 'camion_associe', 'camion_associe_info', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'volume', 'created_at', 'updated_at']
    
    def get_capacite(self, obj) -> float | None:
        """Convertir la capacité en float."""
        return float(obj.capacite) if obj.capacite is not None else None
    
    def get_tare_theorique(self, obj) -> float | None:
        """Convertir la tare théorique en float."""
        return float(obj.tare_theorique) if obj.tare_theorique is not None else None
    
    def get_camion_associe_info(self, obj) -> dict | None:
        """Retourner les informations du camion associe."""
        if obj.camion_associe:
            return {
                'id': obj.camion_associe.id,
                'immatriculation': obj.camion_associe.immatriculation,
                'marque': obj.camion_associe.marque,
                'modele': obj.camion_associe.modele
            }
        return None
    
    def get_volume_calcule(self, obj) -> float | None:
        """Calculer le volume si pas encore calcule."""
        if not obj.volume and obj.longueur and obj.largeur and obj.hauteur:
            return float(obj.longueur * obj.largeur * obj.hauteur)
        return float(obj.volume) if obj.volume else None


class RemorqueListSerializer(serializers.ModelSerializer):
    """Serialiseur de liste pour le modele Remorque."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    # Convertir les DecimalField en float pour le frontend
    capacite = serializers.SerializerMethodField()
    tare_theorique = serializers.SerializerMethodField()
    
    def get_capacite(self, obj) -> float | None:
        """Convertir la capacité en float."""
        return float(obj.capacite) if obj.capacite is not None else None
    
    def get_tare_theorique(self, obj) -> float | None:
        """Convertir la tare théorique en float."""
        return float(obj.tare_theorique) if obj.tare_theorique is not None else None
    
    class Meta:
        model = Remorque
        fields = [
            'id', 'immatriculation', 'marque', 'modele', 'capacite', 'proprietaire',
            'longueur', 'largeur', 'hauteur', 'tare_theorique', 'volume',
            'statut', 'statut_display', 'notes', 'camion_associe', 'created_at', 'updated_at'
        ]


class RemorqueUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la mise à jour du modele Remorque."""
    class Meta:
        model = Remorque
        fields = [
            'id', 'immatriculation', 'marque', 'modele', 'capacite', 'proprietaire',
            'longueur', 'largeur', 'hauteur', 'tare_theorique', 'volume',
            'statut', 'notes', 'camion_associe', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'volume', 'created_at', 'updated_at']


class CamionSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Camion."""
    remorques_associees = RemorqueSerializer(many=True, read_only=True)
    type_vehicule_display = serializers.CharField(source='get_type_vehicule_display', read_only=True)
    
    # Convertir les DecimalField en float pour le frontend
    capacite = serializers.SerializerMethodField()
    tare_theorique = serializers.SerializerMethodField()
    poids_tare_moyen = serializers.SerializerMethodField()
    
    def get_capacite(self, obj) -> float | None:
        return float(obj.capacite) if obj.capacite is not None else None
    
    def get_tare_theorique(self, obj) -> float | None:
        return float(obj.tare_theorique) if obj.tare_theorique is not None else None
    
    def get_poids_tare_moyen(self, obj) -> float | None:
        return float(obj.poids_tare_moyen) if obj.poids_tare_moyen is not None else None
    
    class Meta:
        model = Camion
        fields = [
            'id', 'immatriculation', 'type_vehicule', 'type_vehicule_display', 'marque', 'modele', 'capacite', 'proprietaire',
            'nombre_passages', 'tare_theorique', 'derniere_pesee', 'poids_tare_moyen',
            'remorques_associees', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'derniere_pesee', 'poids_tare_moyen', 'created_at', 'updated_at']


class CamionCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la creation du modele Camion."""
    
    class Meta:
        model = Camion
        fields = [
            'immatriculation', 'type_vehicule', 'marque', 'modele', 'capacite', 'proprietaire',
            'nombre_passages', 'tare_theorique'
        ]
    
    def validate_immatriculation(self, value):
        """Validation souple de l'immatriculation pour accepter plusieurs formats."""
        if not value:
            return value
        
        import re
        
        # Nettoyer l'immatriculation (enlever les espaces, mettre en majuscules)
        immatriculation = str(value).strip().upper().replace(' ', '')
        
        # Validation souple : accepter les immatriculations avec lettres et chiffres
        # Longueur minimale : 5 caractères, maximale : 15 caractères
        # Doit contenir au moins une lettre et un chiffre
        if len(immatriculation) < 5 or len(immatriculation) > 15:
            raise serializers.ValidationError(
                "L'immatriculation doit contenir entre 5 et 15 caractères."
            )
        
        # Vérifier qu'il y a au moins une lettre et un chiffre
        has_letter = bool(re.search(r'[A-Z]', immatriculation))
        has_digit = bool(re.search(r'[0-9]', immatriculation))
        
        if not has_letter or not has_digit:
            raise serializers.ValidationError(
                "L'immatriculation doit contenir au moins une lettre et un chiffre."
            )
        
        # Vérifier que seuls les caractères alphanumériques et tirets sont autorisés
        if not re.match(r'^[A-Z0-9\-]+$', immatriculation):
            raise serializers.ValidationError(
                "L'immatriculation ne peut contenir que des lettres, chiffres et tirets."
            )
        
        return immatriculation
    
    def validate(self, data):
        """Validation personnalisee pour la creation de camion."""
        # Appliquer les valeurs par defaut seulement si les champs sont None ou vides
        # et seulement pour les champs qui ont des valeurs par defaut dans le modele
        
        # Si capacite est None, utiliser la valeur par defaut
        if data.get('capacite') is None:
            data['capacite'] = 0.00
        
        return data


class CamionUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la mise à jour du modele Camion."""
    
    class Meta:
        model = Camion
        fields = [
            'immatriculation', 'type_vehicule', 'marque', 'modele', 'capacite', 'proprietaire',
            'nombre_passages', 'tare_theorique'
        ]
    
    def validate_immatriculation(self, value):
        """Validation souple de l'immatriculation pour accepter plusieurs formats."""
        if not value:
            return value
        
        import re
        
        # Nettoyer l'immatriculation (enlever les espaces, mettre en majuscules)
        immatriculation = str(value).strip().upper().replace(' ', '')
        
        # Validation souple : accepter les immatriculations avec lettres et chiffres
        # Longueur minimale : 5 caractères, maximale : 15 caractères
        # Doit contenir au moins une lettre et un chiffre
        if len(immatriculation) < 5 or len(immatriculation) > 15:
            raise serializers.ValidationError(
                "L'immatriculation doit contenir entre 5 et 15 caractères."
            )
        
        # Vérifier qu'il y a au moins une lettre et un chiffre
        has_letter = bool(re.search(r'[A-Z]', immatriculation))
        has_digit = bool(re.search(r'[0-9]', immatriculation))
        
        if not has_letter or not has_digit:
            raise serializers.ValidationError(
                "L'immatriculation doit contenir au moins une lettre et un chiffre."
            )
        
        # Vérifier que seuls les caractères alphanumériques et tirets sont autorisés
        if not re.match(r'^[A-Z0-9\-]+$', immatriculation):
            raise serializers.ValidationError(
                "L'immatriculation ne peut contenir que des lettres, chiffres et tirets."
            )
        
        return immatriculation


class CamionListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les camions."""
    type_vehicule_display = serializers.CharField(source='get_type_vehicule_display', read_only=True)
    
    # Convertir les DecimalField en float pour le frontend
    capacite = serializers.SerializerMethodField()
    tare_theorique = serializers.SerializerMethodField()
    poids_tare_moyen = serializers.SerializerMethodField()
    
    def get_capacite(self, obj) -> float | None:
        return float(obj.capacite) if obj.capacite is not None else None
    
    def get_tare_theorique(self, obj) -> float | None:
        return float(obj.tare_theorique) if obj.tare_theorique is not None else None
    
    def get_poids_tare_moyen(self, obj) -> float | None:
        return float(obj.poids_tare_moyen) if obj.poids_tare_moyen is not None else None
    
    class Meta:
        model = Camion
        fields = [
            'id', 'immatriculation', 'type_vehicule', 'type_vehicule_display', 'marque', 'modele', 'capacite', 'proprietaire',
            'nombre_passages', 'tare_theorique', 'derniere_pesee', 'poids_tare_moyen',
            'remorques_associees', 'created_at', 'updated_at'
        ]


class ChauffeurSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Chauffeur."""
    camions_info = serializers.SerializerMethodField()
    
    def get_camions_info(self, obj) -> list[dict]:
        """Retourner les informations des camions associés."""
        return [
            {
                'id': camion.id,
                'immatriculation': camion.immatriculation,
                'marque': camion.marque,
                'modele': camion.modele
            }
            for camion in obj.camions.all()
        ]
    
    class Meta:
        model = Chauffeur
        fields = [
            'id', 'nom', 'prenom', 'permis', 'telephone', 'email', 'nombre_livraisons',
            'camions', 'camions_info', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'nombre_livraisons', 'created_at', 'updated_at']


class ChauffeurListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les chauffeurs."""
    camions_count = serializers.SerializerMethodField()
    camions_info = serializers.SerializerMethodField()
    
    def get_camions_count(self, obj) -> int:
        """Retourner le nombre de camions associés."""
        return obj.camions.count()
    
    def get_camions_info(self, obj) -> list[dict]:
        """Retourner les informations des camions associés."""
        return [
            {
                'id': camion.id,
                'immatriculation': camion.immatriculation,
                'marque': camion.marque,
                'modele': camion.modele
            }
            for camion in obj.camions.all()
        ]
    
    class Meta:
        model = Chauffeur
        fields = [
            'id', 'nom', 'prenom', 'permis', 'telephone', 'email', 'nombre_livraisons',
            'camions_count', 'camions_info'
        ]


class ClientSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Client."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    secteur_display = serializers.CharField(source='get_secteur_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Client
        fields = [
            'id', 'code_client', 'nom', 'type', 'type_display', 'adresse', 'telephone',
            'email', 'secteur', 'secteur_display', 'statut', 'statut_display',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ExportateurSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Exportateur."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Exportateur
        fields = [
            'id', 'nom', 'type', 'type_display', 'adresse', 'telephone',
            'email', 'statut', 'statut_display', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TransporteurSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Transporteur."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Transporteur
        fields = [
            'id', 'nom', 'adresse', 'telephone', 'email', 'zone',
            'statut', 'statut_display', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class TransporteurListSerializer(serializers.ModelSerializer):
    """Serialiseur de liste pour le modele Transporteur."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    
    class Meta:
        model = Transporteur
        fields = [
            'id', 'nom', 'adresse', 'telephone', 'email', 'zone',
            'statut', 'statut_display', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class FournisseurSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Fournisseur."""
    
    class Meta:
        model = Fournisseur
        fields = [
            'id', 'code_supplier', 'nom', 'adresse', 'contact', 'email', 'cooperative',
            'certifications', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class FournisseurListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les fournisseurs."""
    
    class Meta:
        model = Fournisseur
        fields = [
            'id', 'code_supplier', 'nom', 'cooperative', 'contact', 'email'
        ]





class FicheSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Fiche."""
    type_fichier_display = serializers.CharField(source='get_type_fichier_display', read_only=True)
    taille_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = Fiche
        fields = [
            'id', 'numero', 'fichier', 'type_fichier', 'type_fichier_display',
            'taille', 'taille_mb', 'description', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'taille', 'created_at', 'updated_at']
    
    def get_taille_mb(self, obj) -> float:
        return obj.get_taille_mb()


class AnalyseQualiteSerializer(serializers.ModelSerializer):
    """Serialiseur pour l'analyse qualite."""
    quality_decision_display = serializers.CharField(source='get_quality_decision_display', read_only=True)
    quality_level_display = serializers.CharField(source='get_quality_level_display', read_only=True)
    analysed_by_username = serializers.CharField(source='analysed_by.username', read_only=True)
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    
    class Meta:
        model = AnalyseQualite
        fields = [
            'id', 'pesee', 'pesee_reference',
            # Nouveaux champs
            'grainnage', 'refraction_sacherie', 'humidite', 'quality', 'quality_level', 'quality_level_display',
            # Anciens champs (pour compatibilite)
            'moisture', 'proteins', 'quality_numbers', 'refraction_hum', 'refraction_qlt', 'hectoliter_weight',
            'impurities', 'broken_grains', 'germinated_grains',
            # Champs communs
            'quality_decision', 'quality_decision_display',
            'quality_score', 'observations',
            'analysed_by', 'analysed_by_username',
            'analysed_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'analysed_at', 'created_at', 'updated_at', 'quality_score']
    
    def create(self, validated_data):
        """Creer une analyse qualite et calculer le score."""
        # Calculer le score de qualite
        instance = super().create(validated_data)
        instance.quality_score = instance.calculate_quality_score()
        instance.save()
        return instance
    
    def update(self, instance, validated_data):
        """Mettre a jour une analyse qualite et recalculer le score."""
        instance = super().update(instance, validated_data)
        instance.quality_score = instance.calculate_quality_score()
        instance.save()
        return instance


class MagasinSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Magasin."""
    type_magasin_display = serializers.CharField(source='get_type_magasin_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    site_nom = serializers.CharField(source='site.nom', read_only=True)
    adresse_complete = serializers.SerializerMethodField()
    coordonnees_gps = serializers.SerializerMethodField()
    produits_acceptes_noms = serializers.SerializerMethodField()
    
    class Meta:
        model = Magasin
        fields = [
            'id', 'nom', 'code', 'type_magasin', 'type_magasin_display',
            'adresse', 'ville', 'region', 'pays', 'code_postal', 'adresse_complete',
            'latitude', 'longitude', 'coordonnees_gps',
            'capacite_maximale', 'surface', 'hauteur',
            'equipements', 'installations',
            'responsable_nom', 'responsable_telephone', 'responsable_email',
            'statut', 'statut_display', 'est_operational',
            'horaires_ouverture', 'site', 'site_nom',
            'produits_acceptes', 'produits_acceptes_noms',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_adresse_complete(self, obj) -> str:
        """Retourne l'adresse complete du magasin."""
        parts = [obj.adresse, obj.ville, obj.region, obj.pays]
        return ', '.join(filter(None, parts))
    
    def get_coordonnees_gps(self, obj) -> str | None:
        """Retourne les coordonnees GPS si disponibles."""
        if obj.latitude and obj.longitude:
            return f"{obj.latitude}, {obj.longitude}"
        return None
    
    def get_produits_acceptes_noms(self, obj) -> list[str]:
        """Retourne la liste des noms des produits acceptes."""
        return [produit.nom for produit in obj.produits_acceptes.all()]


class ConvoyeurSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Convoyeur."""
    type_identification_display = serializers.CharField(source='get_type_identification_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    niveau_acces_display = serializers.CharField(source='get_niveau_acces_display', read_only=True)
    camion_attache_info = serializers.SerializerMethodField()
    nom_complet_display = serializers.SerializerMethodField()
    est_disponible = serializers.SerializerMethodField()
    
    # Seul le nom est obligatoire, les autres champs sont optionnels
    prenom = serializers.CharField(required=False, allow_blank=True, max_length=100)
    numero_identification = serializers.CharField(required=False, allow_blank=True, allow_null=True, max_length=50)
    telephone = serializers.CharField(required=False, allow_blank=True, max_length=20)
    
    class Meta:
        model = Convoyeur
        fields = [
            'id', 'nom', 'prenom', 'nom_complet', 'nom_complet_display',
            'numero_identification', 'type_identification', 'type_identification_display',
            'telephone', 'telephone_secondaire', 'email',
            'adresse', 'ville',
            'entreprise', 'fonction', 'numero_badge',
            'statut', 'statut_display', 'est_autorise', 'est_disponible',
            'camion_attache', 'camion_attache_info',
            'niveau_acces', 'niveau_acces_display', 'zones_autorisees',
            'certifications', 'formations', 'date_derniere_formation',
            'nombre_accompagnements', 'date_dernier_accompagnement',
            'notes', 'observations_securite',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'nombre_accompagnements', 'date_dernier_accompagnement', 'created_at', 'updated_at']
    
    def get_camion_attache_info(self, obj) -> dict | None:
        """Retourne les informations du camion attache."""
        if obj.camion_attache:
            return {
                'id': obj.camion_attache.id,
                'immatriculation': obj.camion_attache.immatriculation,
                'marque': obj.camion_attache.marque,
                'modele': obj.camion_attache.modele
            }
        return None
    
    def get_nom_complet_display(self, obj) -> str:
        """Retourne le nom complet formate."""
        return obj.nom_complet or f"{obj.prenom} {obj.nom}"
    
    def get_est_disponible(self, obj) -> bool:
        """Verifie si le convoyeur est disponible."""
        return obj.statut == 'ACTIF' and obj.est_autorise


class PeseeSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Pesee avec toutes les relations completes."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.CharField(source='get_processus_display', read_only=True)
    lot_code = serializers.CharField(source='lot.code', read_only=True, default=None)
    
    # Champs de compatibilite (pour l'ancien format)
    camion_immatriculation = serializers.CharField(source='camion.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.__str__', read_only=True)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)
    pont_bascule_numéro = serializers.CharField(source='pont_bascule.numéro', read_only=True)
    remorque_numero = serializers.CharField(source='remorque.numero', read_only=True)
    transporteur_nom = serializers.CharField(source='transporteur.nom', read_only=True)
    client_nom = serializers.CharField(source='client.nom', read_only=True)
    exportateur_nom = serializers.CharField(source='exportateur.nom', read_only=True)
    convoyeur_nom = serializers.CharField(source='convoyeur.__str__', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    campagne_code = serializers.CharField(source='campagne.code', read_only=True, default=None)
    campagne_nom = serializers.CharField(source='campagne.nom', read_only=True, default=None)
    
    # Champs pour les agents
    agent_premiere_pesee_nom = serializers.CharField(source='agent_premiere_pesee.get_full_name', read_only=True)
    agent_analyse_qualite_nom = serializers.CharField(source='agent_analyse_qualite.get_full_name', read_only=True)
    agent_deuxieme_pesee_nom = serializers.CharField(source='agent_deuxieme_pesee.get_full_name', read_only=True)
    
    # Objets complets des relations
    camion_info = CamionSerializer(source='camion', read_only=True)
    chauffeur_info = ChauffeurSerializer(source='chauffeur', read_only=True)
    produit_info = ProduitSerializer(source='produit', read_only=True)
    fournisseur_info = FournisseurSerializer(source='fournisseur', read_only=True)
    client_info = ClientSerializer(source='client', read_only=True)
    exportateur_info = ExportateurSerializer(source='exportateur', read_only=True)
    transporteur_info = TransporteurSerializer(source='transporteur', read_only=True)
    remorque_info = RemorqueSerializer(source='remorque', read_only=True)
    convoyeur_info = ConvoyeurSerializer(source='convoyeur', read_only=True)
    magasin_info = MagasinSerializer(source='magasin', read_only=True)
    fiche_info = FicheSerializer(source='fiche', read_only=True)
    
    # Relation avec l'analyse qualité
    analyse_qualite = AnalyseQualiteSerializer(read_only=True)
    
    def to_representation(self, instance):
        """
        Surcharger pour s'assurer que l'analyse qualité correspond bien à cette pesée.
        Vérifie que l'ID de la pesée dans l'analyse qualité correspond bien à l'instance.
        """
        representation = super().to_representation(instance)
        
        # Vérifier que l'analyse qualité correspond bien à cette pesée
        # (sécurité supplémentaire pour éviter les problèmes de cache ou de jointure)
        if representation.get('analyse_qualite') and instance.analyse_qualite:
            analyse_qualite_data = representation['analyse_qualite']
            # Vérifier que l'ID de la pesée dans l'analyse qualité correspond
            if analyse_qualite_data.get('pesee') != instance.id:
                # Si les IDs ne correspondent pas, ne pas inclure l'analyse qualité
                # Cela ne devrait jamais arriver avec une relation OneToOne, mais c'est une sécurité
                representation['analyse_qualite'] = None
            else:
                # S'assurer que pesee_reference correspond bien
                if analyse_qualite_data.get('pesee_reference') != instance.reference:
                    # Corriger la référence si nécessaire
                    analyse_qualite_data['pesee_reference'] = instance.reference
        
        return attach_global_sequence_to_reference(representation)
    
    class Meta:
        model = Pesee
        fields = [
            'id', 'reference', 'date_heure', 'statut', 'statut_display',
            'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
            'type_pesee', 'type_pesee_display', 'processus', 'processus_display', 'poids_brut', 'poids_tare', 'poids_net',
            'heure_entree', 'heure_sortie', 'date_heure_premiere_pesee', 'date_heure_deuxieme_pesee',
            'observations', 'observations_finales',
            'duree_totale', 'provenance', 'connaissement', 'destination', 'magasin', 'numero_lot',
            'lot', 'lot_code',
            'numero_transfert', 'sticker', 'nb_sacs_declares', 'nb_sacs_sains',
            'nb_sacs_recond', 'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes',
            'nb_sacs_acceptes', 'poids_declares', 'poids_acceptes',
            # IDs des relations (pour la compatibilite)
            'camion', 'chauffeur', 'produit', 'fournisseur', 'agent', 'pont_bascule',
            'remorque', 'transporteur', 'client', 'exportateur', 'convoyeur', 'fiche',
            'campagne',
            # Champs pour les agents
            'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee',
            # Champs de compatibilite (noms simples)
            'camion_immatriculation', 'chauffeur_nom', 'produit_nom', 'fournisseur_nom',
            'agent_nom', 'pont_bascule_numéro', 'remorque_numero', 'transporteur_nom',
            'client_nom', 'exportateur_nom', 'convoyeur_nom', 'magasin_nom',
            'campagne_code', 'campagne_nom',
            # Noms des agents
            'agent_premiere_pesee_nom', 'agent_analyse_qualite_nom', 'agent_deuxieme_pesee_nom',
            # Objets complets des relations
            'camion_info', 'chauffeur_info', 'produit_info', 'fournisseur_info',
            'client_info', 'exportateur_info', 'transporteur_info', 'remorque_info',
            'convoyeur_info', 'magasin_info', 'fiche_info',
            # Relation avec l'analyse qualité
            'analyse_qualite',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'poids_net', 'heure_entree', 'date_heure_premiere_pesee',
            'date_heure_deuxieme_pesee', 'duree_totale',
            'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
            'created_at', 'updated_at'
        ]


class PeseeCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour creer une nouvelle pesee."""
    
    # Alias pour la compatibilite avec le frontend
    vehicule = serializers.PrimaryKeyRelatedField(
        source='camion',
        queryset=Camion.objects.all(),
        required=False,
        help_text='ID du camion (alias pour camion)'
    )
    lot_code = serializers.CharField(source='lot.code', read_only=True, default=None)
    magasin = serializers.CharField(required=False, allow_null=True, allow_blank=True)
    
    # Champs de compatibilite (pour l'ancien format) - en lecture seule
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.CharField(source='get_processus_display', read_only=True)
    camion_immatriculation = serializers.CharField(source='camion.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.__str__', read_only=True)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)
    pont_bascule_numéro = serializers.CharField(source='pont_bascule.numéro', read_only=True)
    remorque_numero = serializers.CharField(source='remorque.numero', read_only=True)
    transporteur_nom = serializers.CharField(source='transporteur.nom', read_only=True)
    client_nom = serializers.CharField(source='client.nom', read_only=True)
    exportateur_nom = serializers.CharField(source='exportateur.nom', read_only=True)
    convoyeur_nom = serializers.CharField(source='convoyeur.__str__', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    campagne_code = serializers.CharField(source='campagne.code', read_only=True, default=None)
    campagne_nom = serializers.CharField(source='campagne.nom', read_only=True, default=None)
    
    # Champs pour les agents - en lecture seule
    agent_premiere_pesee_nom = serializers.CharField(source='agent_premiere_pesee.get_full_name', read_only=True)
    agent_analyse_qualite_nom = serializers.CharField(source='agent_analyse_qualite.get_full_name', read_only=True)
    agent_deuxieme_pesee_nom = serializers.CharField(source='agent_deuxieme_pesee.get_full_name', read_only=True)
    
    # Objets complets des relations - en lecture seule
    camion_info = CamionSerializer(source='camion', read_only=True)
    chauffeur_info = ChauffeurSerializer(source='chauffeur', read_only=True)
    produit_info = ProduitSerializer(source='produit', read_only=True)
    fournisseur_info = FournisseurSerializer(source='fournisseur', read_only=True)
    client_info = ClientSerializer(source='client', read_only=True)
    exportateur_info = ExportateurSerializer(source='exportateur', read_only=True)
    transporteur_info = TransporteurSerializer(source='transporteur', read_only=True)
    remorque_info = RemorqueSerializer(source='remorque', read_only=True)
    convoyeur_info = ConvoyeurSerializer(source='convoyeur', read_only=True)
    magasin_info = MagasinSerializer(source='magasin', read_only=True)
    fiche_info = FicheSerializer(source='fiche', read_only=True)
    
    # Relation avec l'analyse qualité - en lecture seule
    analyse_qualite = AnalyseQualiteSerializer(read_only=True)
    
    class Meta:
        model = Pesee
        fields = [
            # Champs de base
            'id', 'reference', 'date_heure', 'statut', 'statut_display',
            'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
            'type_pesee', 'type_pesee_display', 'processus', 'processus_display', 'poids_brut', 'poids_tare', 'poids_net',
            'heure_entree', 'heure_sortie', 'date_heure_premiere_pesee', 'date_heure_deuxieme_pesee',
            'observations', 'observations_finales',
            'duree_totale', 'provenance', 'connaissement', 'destination', 'magasin', 'numero_lot',
            'lot', 'lot_code',
            'numero_transfert', 'sticker', 'nb_sacs_declares', 'nb_sacs_sains',
            'nb_sacs_recond', 'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes',
            'nb_sacs_acceptes', 'poids_declares', 'poids_acceptes',
            # IDs des relations (pour la compatibilite)
            'camion', 'chauffeur', 'produit', 'fournisseur', 'agent', 'pont_bascule',
            'remorque', 'transporteur', 'client', 'exportateur', 'convoyeur', 'fiche',
            'campagne',
            # Champs pour les agents
            'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee',
            # Champs de compatibilite (noms simples)
            'camion_immatriculation', 'chauffeur_nom', 'produit_nom', 'fournisseur_nom',
            'agent_nom', 'pont_bascule_numéro', 'remorque_numero', 'transporteur_nom',
            'client_nom', 'exportateur_nom', 'convoyeur_nom', 'magasin_nom',
            'campagne_code', 'campagne_nom',
            # Noms des agents
            'agent_premiere_pesee_nom', 'agent_analyse_qualite_nom', 'agent_deuxieme_pesee_nom',
            # Objets complets des relations
            'camion_info', 'chauffeur_info', 'produit_info', 'fournisseur_info',
            'client_info', 'exportateur_info', 'transporteur_info', 'remorque_info',
            'convoyeur_info', 'magasin_info', 'fiche_info',
            # Relation avec l'analyse qualité
            'analyse_qualite',
            # Alias pour la compatibilite
            'vehicule',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'date_heure_premiere_pesee', 'date_heure_deuxieme_pesee',
            'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
        ]
        extra_kwargs = {
            'reference': {'required': False},  # Auto-genere
            'observations': {'required': False},
            'remorque': {'required': False},
            'transporteur': {'required': False},
            'client': {'required': False},
            'exportateur': {'required': False},
            'fiche': {'required': False},
            'connaissement': {'required': False},
            'sticker': {'required': False},
            'camion': {'required': False},  # Remplace par vehicule
            'convoyeur': {'required': False},  # Optionnel
            'pont_bascule': {'required': False},  # Optionnel
            'type_pesee': {'required': False},  # Optionnel
            'campagne': {'required': False},
            # Tous les agents sont optionnels - remplis automatiquement
            'agent': {'required': False},
            'agent_premiere_pesee': {'required': False},
            'agent_analyse_qualite': {'required': False},
            'agent_deuxieme_pesee': {'required': False},
            # Champs d'analyse qualité optionnels
            'nb_sacs_declares': {'required': False},
            'nb_sacs_sains': {'required': False},
            'nb_sacs_recond': {'required': False},
            'nb_sacs_humides': {'required': False},
            'nb_sacs_dechires': {'required': False},
            'nb_sacs_rejetes': {'required': False},
            'nb_sacs_acceptes': {'required': False},
            # Horaires optionnels
            'heure_entree': {'required': False},
            'heure_sortie': {'required': False},
            'duree_totale': {'required': False},
            'observations_finales': {'required': False},
        }
    
    def validate_reference(self, value):
        """Verifier que la reference est unique."""
        if value and Pesee.objects.filter(reference=value).exists():
            raise serializers.ValidationError(
                "Une pesee avec cette reference existe deja."
            )
        return value

    def validate_magasin(self, value):
        """Accept magasin PK or name (frontend compatibility)."""
        if value in (None, ''):
            return None
        from .models import Magasin
        if isinstance(value, Magasin):
            return value
        if isinstance(value, int) or (isinstance(value, str) and value.isdigit()):
            try:
                return Magasin.objects.get(pk=int(value))
            except Magasin.DoesNotExist as exc:
                raise serializers.ValidationError("Magasin introuvable.") from exc
        magasin = Magasin.objects.filter(nom__iexact=str(value)).first()
        if magasin is None:
            magasin = Magasin.objects.filter(code__iexact=str(value)).first()
        if magasin is None:
            # Soft-ignore unknown string labels from older clients
            return None
        return magasin
    
    def validate(self, attrs):
        """Valider les donnees de la pesee."""
        # Gerer l'alias vehicule -> camion
        if 'vehicule' in attrs:
            attrs['camion'] = attrs.pop('vehicule')

        if not attrs.get('camion'):
            raise serializers.ValidationError({
                'vehicule': "Ce champ est obligatoire (ou 'camion')."
            })
        
        # Determiner le processus (standard par defaut)
        processus = attrs.get('processus', 'standard')
        is_inverted = processus == 'inverted'
        
        # En mode inversé, poids_brut peut être null temporairement
        # (sera mis à jour à l'étape 3 avec le vrai poids brut)
        if is_inverted:
            # En mode inversé, si on a seulement poids_tare, poids_brut peut être null
            if attrs.get('poids_tare') and not attrs.get('poids_brut'):
                # Si seulement poids_tare est fourni, poids_brut reste null (OK)
                pass
            elif attrs.get('poids_brut') and attrs['poids_brut'] > 0:
                # Si poids_brut > 0, il doit être > poids_tare
                if attrs.get('poids_tare') and attrs['poids_brut'] <= attrs['poids_tare']:
                    raise serializers.ValidationError(
                        "Le poids brut doit etre superieur au poids tare."
                    )
        else:
            # Mode standard : poids_brut doit être positif
            if attrs.get('poids_brut') and attrs['poids_brut'] <= 0:
                raise serializers.ValidationError(
                    "Le poids brut doit etre superieur a 0."
                )
            
            # Verifier que le poids brut > poids tare si les deux sont fournis
            if (attrs.get('poids_brut') and attrs.get('poids_tare') and 
                attrs['poids_brut'] <= attrs['poids_tare']):
                raise serializers.ValidationError(
                    "Le poids brut doit etre superieur au poids tare."
                )
        
        # Verifier que le poids tare est positif si fourni
        if attrs.get('poids_tare') and attrs['poids_tare'] <= 0:
            raise serializers.ValidationError(
                "Le poids tare doit etre superieur a 0."
            )
        
        return attrs
    
    def validate_poids_brut(self, value):
        """Valider le poids brut."""
        # Accepter None (null) pour le mode inversé
        # La validation complète sera faite dans validate() selon le processus
        if value is None:
            return value
        # Pour les autres valeurs, utiliser le validateur standard
        from core.utils.validators import validate_weight
        return validate_weight(value)
    
    def create(self, validated_data):
        """Creer une nouvelle pesee avec gestion des champs optionnels."""
        from django.utils import timezone
        from .models import PeseeSequence

        # Allouer les 4 séquences (générale, annuelle, mensuelle, journalière)
        now = timezone.localtime(timezone.now())
        sequences = PeseeSequence.allocate_all(when=now)
        validated_data.update(sequences)

        # Generer automatiquement la reference si elle n'est pas fournie
        if 'reference' not in validated_data or not validated_data['reference']:
            validated_data['reference'] = self.generate_reference(
                sequence_generale=sequences['sequence_generale'],
                when=now,
            )
        
        # Definir le statut par defaut si non fourni
        if 'statut' not in validated_data:
            validated_data['statut'] = StatutPesee.BRUT_ENREGISTRE
        
        # Definir l'agent principal (utilisateur connecte)
        if 'agent' not in validated_data:
            request = self.context.get('request')
            if request and hasattr(request, 'user'):
                validated_data['agent'] = request.user
        
        # Definir le pont bascule par defaut si non fourni
        if 'pont_bascule' not in validated_data:
            from pont_bascule.models import PontBascule
            default_pont = PontBascule.objects.first()
            if default_pont:
                validated_data['pont_bascule'] = default_pont
            else:
                raise serializers.ValidationError("Aucun pont bascule disponible")
        
        # Créer la pesée (poids_brut peut être null en mode inversé)
        # Horodatage 1ère pesée si un poids est déjà fourni à la création
        processus = validated_data.get('processus', 'standard')
        is_inverted = processus == 'inverted'
        if is_inverted and validated_data.get('poids_tare') is not None:
            validated_data.setdefault('date_heure_premiere_pesee', now)
            validated_data.setdefault('heure_entree', now.time())
        elif not is_inverted and validated_data.get('poids_brut') is not None:
            validated_data.setdefault('date_heure_premiere_pesee', now)
            validated_data.setdefault('heure_entree', now.time())

        # Rattacher à la campagne active si non fournie
        if not validated_data.get('campagne'):
            request = self.context.get('request')
            tenant = getattr(request, 'active_tenant', None) if request else None
            site = getattr(request, 'active_site', None) if request else None
            from weighing.services.campagne_service import get_campagne_active
            active = get_campagne_active(tenant, site)
            if active:
                if not active.accepte_operations:
                    raise serializers.ValidationError(
                        'La campagne active est suspendue. '
                        'Réouvrez-la ou clôturez-la avant de créer une pesée.'
                    )
                validated_data['campagne'] = active
        else:
            campagne = validated_data['campagne']
            if not campagne.accepte_operations:
                raise serializers.ValidationError(
                    f'La campagne {campagne.code} n\'accepte pas de nouvelles opérations '
                    f'(statut : {campagne.get_statut_display()}).'
                )

        pesee = super().create(validated_data)
        
        return pesee

    def to_representation(self, instance):
        return attach_global_sequence_to_reference(super().to_representation(instance))
    
    def generate_reference(self, sequence_generale=None, when=None):
        """Generer une reference unique pour la pesee.

        Ancien format conserve : PES-AAMMJJ-HHMM-X
        (AA annee, MM mois, JJ jour, HH heure, MM minute, X aleatoire)
        Seule la sequence GLOBALE est ajoutee : PES-AAMMJJ-HHMM-X-G
        Les sequences annuelle / mensuelle / journaliere ne font pas partie du code.
        """
        from datetime import datetime
        import random
        from django.utils import timezone as dj_timezone

        now = when or dj_timezone.localtime(dj_timezone.now())
        if isinstance(now, datetime) and dj_timezone.is_aware(now):
            now = dj_timezone.localtime(now)

        timestamp = now.strftime('%y%m%d-%H%M')
        seq_suffix = (
            f"-{int(sequence_generale)}"
            if sequence_generale is not None
            else ''
        )

        random_suffix = f"{random.randint(10, 99)}"
        reference = f"PES-{timestamp}-{random_suffix}{seq_suffix}"

        while Pesee.objects.filter(reference=reference).exists():
            random_suffix = f"{random.randint(10, 99)}"
            reference = f"PES-{timestamp}-{random_suffix}{seq_suffix}"

        return reference


class PeseeModificationSerializer(serializers.ModelSerializer):
    """Serializer spécial pour la modification des pesées complétées - SANS AUCUNE VALIDATION."""
    class Meta:
        model = Pesee
        fields = [
            'type_pesee', 'produit', 'conditionnement', 'camion', 'remorque',
            'transporteur', 'chauffeur', 'convoyeur', 'client', 'fournisseur',
            'exportateur', 'provenance', 'connaissement', 'numero_transfert',
            'sticker', 'poids_brut', 'poids_tare', 'poids_net', 'statut', 'processus',
            'numero_lot', 'observations', 'heure_entree', 'heure_sortie',
            'nb_sacs_declares', 'nb_sacs_sains', 'nb_sacs_recond',
            'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes',
            'nb_sacs_acceptes', 'poids_acceptes', 'magasin', 'destination'
        ]
        extra_kwargs = {
            'heure_entree': {'required': False},
            'heure_sortie': {'required': False},
            'duree_totale': {'required': False},
        }
    
    # PAS DE MÉTHODE VALIDATE - aucune validation bloquante

class PeseeUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour mettre a jour une pesee."""
    
    # Définitions explicites des ForeignKey pour une gestion correcte
    magasin = serializers.PrimaryKeyRelatedField(
        queryset=Magasin.objects.all(),
        required=False,
        allow_null=True
    )
    
    # Champs de compatibilite (pour l'ancien format) - en lecture seule
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.CharField(source='get_processus_display', read_only=True)
    camion_immatriculation = serializers.CharField(source='camion.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.__str__', read_only=True)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)
    pont_bascule_numéro = serializers.CharField(source='pont_bascule.numéro', read_only=True)
    remorque_numero = serializers.CharField(source='remorque.numero', read_only=True)
    transporteur_nom = serializers.CharField(source='transporteur.nom', read_only=True)
    client_nom = serializers.CharField(source='client.nom', read_only=True)
    exportateur_nom = serializers.CharField(source='exportateur.nom', read_only=True)
    convoyeur_nom = serializers.CharField(source='convoyeur.__str__', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    
    # Champs pour les agents - en lecture seule
    agent_premiere_pesee_nom = serializers.CharField(source='agent_premiere_pesee.get_full_name', read_only=True)
    agent_analyse_qualite_nom = serializers.CharField(source='agent_analyse_qualite.get_full_name', read_only=True)
    agent_deuxieme_pesee_nom = serializers.CharField(source='agent_deuxieme_pesee.get_full_name', read_only=True)
    
    # Objets complets des relations - en lecture seule
    camion_info = CamionSerializer(source='camion', read_only=True)
    chauffeur_info = ChauffeurSerializer(source='chauffeur', read_only=True)
    produit_info = ProduitSerializer(source='produit', read_only=True)
    fournisseur_info = FournisseurSerializer(source='fournisseur', read_only=True)
    client_info = ClientSerializer(source='client', read_only=True)
    exportateur_info = ExportateurSerializer(source='exportateur', read_only=True)
    transporteur_info = TransporteurSerializer(source='transporteur', read_only=True)
    remorque_info = RemorqueSerializer(source='remorque', read_only=True)
    convoyeur_info = ConvoyeurSerializer(source='convoyeur', read_only=True)
    magasin_info = MagasinSerializer(source='magasin', read_only=True)
    fiche_info = FicheSerializer(source='fiche', read_only=True)
    
    # Relation avec l'analyse qualité - en lecture seule
    analyse_qualite = AnalyseQualiteSerializer(read_only=True)
    
    class Meta:
        model = Pesee
        fields = [
            # Champs de base
            'id', 'reference', 'date_heure', 'statut', 'statut_display',
            'type_pesee', 'type_pesee_display', 'processus', 'processus_display', 'poids_brut', 'poids_tare', 'poids_net',
            'heure_entree', 'heure_sortie', 'date_heure_premiere_pesee', 'date_heure_deuxieme_pesee',
            'observations', 'observations_finales',
            'duree_totale', 'provenance', 'connaissement', 'destination', 'magasin', 'numero_lot', 'lot',
            'numero_transfert', 'sticker', 'nb_sacs_declares', 'nb_sacs_sains',
            'nb_sacs_recond', 'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes',
            'nb_sacs_acceptes', 'poids_declares', 'poids_acceptes',
            # IDs des relations (pour la compatibilite)
            'camion', 'chauffeur', 'produit', 'fournisseur', 'agent', 'pont_bascule',
            'remorque', 'transporteur', 'client', 'exportateur', 'convoyeur', 'fiche',
            # Champs pour les agents
            'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee',
            # Champs de compatibilite (noms simples)
            'camion_immatriculation', 'chauffeur_nom', 'produit_nom', 'fournisseur_nom',
            'agent_nom', 'pont_bascule_numéro', 'remorque_numero', 'transporteur_nom',
            'client_nom', 'exportateur_nom', 'convoyeur_nom', 'magasin_nom',
            # Noms des agents
            'agent_premiere_pesee_nom', 'agent_analyse_qualite_nom', 'agent_deuxieme_pesee_nom',
            # Objets complets des relations
            'camion_info', 'chauffeur_info', 'produit_info', 'fournisseur_info',
            'client_info', 'exportateur_info', 'transporteur_info', 'remorque_info',
            'convoyeur_info', 'magasin_info', 'fiche_info',
            # Relation avec l'analyse qualité
            'analyse_qualite',
            'created_at', 'updated_at'
        ]
        extra_kwargs = {
            # Tous les agents sont optionnels - remplis automatiquement selon l'étape
            'agent': {'required': False},
            'agent_premiere_pesee': {'required': False},
            'agent_analyse_qualite': {'required': False},
            'agent_deuxieme_pesee': {'required': False},
            # Autres champs optionnels
            'observations': {'required': False},
            'observations_finales': {'required': False},
            'remorque': {'required': False},
            'transporteur': {'required': False},
            'client': {'required': False},
            'exportateur': {'required': False},
            'fiche': {'required': False},
            'connaissement': {'required': False},
            'sticker': {'required': False},
            'pont_bascule': {'required': False},
            'type_pesee': {'required': False},
            'statut': {'required': False},
            'processus': {'required': False},
            'poids_brut': {'required': False, 'allow_null': True},
            'poids_tare': {'required': False, 'allow_null': True},
            'poids_net': {'required': False, 'allow_null': True},
            'nb_sacs_declares': {'required': False},
            'nb_sacs_sains': {'required': False},
            'nb_sacs_recond': {'required': False},
            'nb_sacs_humides': {'required': False},
            'nb_sacs_dechires': {'required': False},
            'nb_sacs_rejetes': {'required': False},
            'nb_sacs_acceptes': {'required': False},
            'heure_entree': {'required': False},
            'heure_sortie': {'required': False},
            'duree_totale': {'required': False},
            'date_heure_premiere_pesee': {'read_only': True},
            'date_heure_deuxieme_pesee': {'read_only': True},
        }
    
    def validate(self, attrs):
        """Validation : bloquer REFOULEE/ANNULEE ; COMPLETEE/ACHEVEE réservé aux admins."""
        instance = self.instance

        if instance.statut in [StatutPesee.ANNULEE, StatutPesee.REFOULEE]:
            raise serializers.ValidationError(
                "Cette pesee ne peut plus etre modifiee."
            )

        if instance.statut in [StatutPesee.COMPLETEE, 'ACHEVEE']:
            request = self.context.get('request')
            user = request.user if request else None
            if not user or not self._user_is_admin(user, request):
                raise serializers.ValidationError(
                    "La modification d'une pesée complète nécessite un droit administrateur."
                )

        return attrs

    def _user_is_admin(self, user, request=None) -> bool:
        if user.is_superuser or user.is_staff:
            return True

        admin_roles = {
            'PLATFORM_SUPER_ADMIN',
            'PLATFORM_ADMIN',
            'TENANT_OWNER',
            'TENANT_ADMIN',
            'SITE_ADMIN',
            'ADMINISTRATEUR',
        }
        tenant_id = getattr(request, 'active_tenant_id', None) if request else None
        site_id = getattr(request, 'active_site_id', None) if request else None
        from core.permissions import get_user_roles
        roles = get_user_roles(user, tenant_id, site_id)
        return any(getattr(role, 'name', None) in admin_roles for role in roles)
    
    
    def update(self, instance, validated_data):
        """Mettre à jour la pesée avec gestion automatique des agents."""
        from weighing.statut_repair import _has_weight

        incoming_brut = validated_data.get('poids_brut', instance.poids_brut)
        incoming_tare = validated_data.get('poids_tare', instance.poids_tare)
        has_brut = _has_weight(incoming_brut)
        has_tare = _has_weight(incoming_tare)

        # Modification manuelle du parcours : ne pas bloquer le retour en inversé.
        # Si on passe en inversé avec un brut sans tare, déplacer le poids vers tare.
        requested_processus = validated_data.get('processus')
        if requested_processus == 'inverted' and has_brut and not has_tare:
            validated_data['poids_tare'] = incoming_brut
            validated_data['poids_brut'] = None
            validated_data['poids_net'] = None
            validated_data.setdefault('statut', StatutPesee.TARE_ENREGISTREE)
            if validated_data.get('statut') in (StatutPesee.BRUT_ENREGISTRE, StatutPesee.EN_ATTENTE_TARE, 'EN_COURS'):
                validated_data['statut'] = StatutPesee.TARE_ENREGISTREE
            has_brut = False
            has_tare = True
        elif requested_processus == 'standard' and has_tare and not has_brut:
            validated_data['poids_brut'] = incoming_tare
            validated_data['poids_tare'] = None
            validated_data['poids_net'] = None
            if validated_data.get('statut') == StatutPesee.TARE_ENREGISTREE:
                validated_data['statut'] = StatutPesee.BRUT_ENREGISTRE
            has_brut = True
            has_tare = False

        # Recalculer le poids net si les composantes de poids / sacs sont modifiées
        weight_fields = ('poids_brut', 'poids_tare', 'poids_acceptes', 'poids_net')
        sac_fields = ('nb_sacs_sains', 'nb_sacs_recond', 'nb_sacs_declares', 'nb_sacs_acceptes')
        if any(field in validated_data for field in weight_fields + sac_fields):
            poids_brut = validated_data.get('poids_brut', instance.poids_brut)
            poids_tare = validated_data.get('poids_tare', instance.poids_tare)
            poids_acceptes = validated_data.get('poids_acceptes', instance.poids_acceptes) or 0
            if poids_brut is not None and poids_tare is not None:
                if 'poids_net' not in validated_data or any(f in validated_data for f in sac_fields + ('poids_acceptes',)):
                    # Si sacs / poids_acceptes changent, forcer le recalcul même si poids_net est fourni incohérent
                    if 'poids_acceptes' in validated_data or any(f in validated_data for f in sac_fields):
                        validated_data['poids_net'] = poids_brut - (poids_tare + poids_acceptes)
                    elif 'poids_net' not in validated_data:
                        validated_data['poids_net'] = poids_brut - (poids_tare + poids_acceptes)
            elif 'poids_net' not in validated_data and (poids_brut is None or poids_tare is None):
                validated_data['poids_net'] = None

        # Horodatages distincts 1ère / 2ème pesée (ne remplace jamais une date existante)
        validated_data = instance.apply_weighing_timestamps(validated_data)

        # Récupérer l'utilisateur connecté
        request = self.context.get('request')
        user = request.user if request and hasattr(request, 'user') else None
        
        if user:
            # Définir l'agent selon l'étape de la pesée
            if 'statut' in validated_data:
                statut = validated_data['statut']
                
                # Agent première pesée (brut)
                if statut == StatutPesee.BRUT_ENREGISTRE and not instance.agent_premiere_pesee:
                    validated_data['agent_premiere_pesee'] = user
                
                # Agent deuxième pesée (tare)
                elif statut == StatutPesee.TARE_ENREGISTREE and not instance.agent_deuxieme_pesee:
                    validated_data['agent_deuxieme_pesee'] = user
                
                # Agent analyse qualité (si applicable)
                elif statut == StatutPesee.COMPLETEE and not instance.agent_analyse_qualite:
                    # Vérifier s'il y a une analyse qualité associée
                    if hasattr(instance, 'analyse_qualite') and instance.analyse_qualite:
                        validated_data['agent_analyse_qualite'] = user
            
            # Toujours mettre à jour l'agent principal si pas défini
            if not instance.agent:
                validated_data['agent'] = user
        
        return super().update(instance, validated_data)


class PeseeListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les pesees avec toutes les informations des relations."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.CharField(source='get_processus_display', read_only=True)
    
    # Champs de compatibilite (pour l'ancien format)
    camion_immatriculation = serializers.CharField(source='camion.immatriculation', read_only=True)
    chauffeur_nom = serializers.CharField(source='chauffeur.__str__', read_only=True)
    produit_nom = serializers.CharField(source='produit.nom', read_only=True)
    fournisseur_nom = serializers.CharField(source='fournisseur.nom', read_only=True)
    agent_nom = serializers.CharField(source='agent.get_full_name', read_only=True)
    pont_bascule_numéro = serializers.CharField(source='pont_bascule.numéro', read_only=True)
    remorque_numero = serializers.CharField(source='remorque.numero', read_only=True)
    transporteur_nom = serializers.CharField(source='transporteur.nom', read_only=True)
    client_nom = serializers.CharField(source='client.nom', read_only=True)
    exportateur_nom = serializers.CharField(source='exportateur.nom', read_only=True)
    convoyeur_nom = serializers.CharField(source='convoyeur.__str__', read_only=True)
    magasin_nom = serializers.CharField(source='magasin.nom', read_only=True)
    campagne_code = serializers.CharField(source='campagne.code', read_only=True, default=None)
    campagne_nom = serializers.CharField(source='campagne.nom', read_only=True, default=None)
    
    # Champs pour les agents
    agent_premiere_pesee_nom = serializers.CharField(source='agent_premiere_pesee.get_full_name', read_only=True)
    agent_analyse_qualite_nom = serializers.CharField(source='agent_analyse_qualite.get_full_name', read_only=True)
    agent_deuxieme_pesee_nom = serializers.CharField(source='agent_deuxieme_pesee.get_full_name', read_only=True)
    
    # Objets complets des relations
    camion_info = CamionSerializer(source='camion', read_only=True)
    chauffeur_info = ChauffeurSerializer(source='chauffeur', read_only=True)
    produit_info = ProduitSerializer(source='produit', read_only=True)
    fournisseur_info = FournisseurSerializer(source='fournisseur', read_only=True)
    client_info = ClientSerializer(source='client', read_only=True)
    exportateur_info = ExportateurSerializer(source='exportateur', read_only=True)
    transporteur_info = TransporteurSerializer(source='transporteur', read_only=True)
    remorque_info = RemorqueSerializer(source='remorque', read_only=True)
    convoyeur_info = ConvoyeurSerializer(source='convoyeur', read_only=True)
    magasin_info = MagasinSerializer(source='magasin', read_only=True)
    fiche_info = FicheSerializer(source='fiche', read_only=True)
    
    # Relation avec l'analyse qualité
    analyse_qualite = AnalyseQualiteSerializer(read_only=True)
    
    def to_representation(self, instance):
        """
        Surcharger pour s'assurer que l'analyse qualité correspond bien à cette pesée.
        Vérifie que l'ID de la pesée dans l'analyse qualité correspond bien à l'instance.
        """
        representation = super().to_representation(instance)
        
        # Vérifier que l'analyse qualité correspond bien à cette pesée
        # (sécurité supplémentaire pour éviter les problèmes de cache ou de jointure)
        if representation.get('analyse_qualite') and instance.analyse_qualite:
            analyse_qualite_data = representation['analyse_qualite']
            # Vérifier que l'ID de la pesée dans l'analyse qualité correspond
            if analyse_qualite_data.get('pesee') != instance.id:
                # Si les IDs ne correspondent pas, ne pas inclure l'analyse qualité
                # Cela ne devrait jamais arriver avec une relation OneToOne, mais c'est une sécurité
                representation['analyse_qualite'] = None
            else:
                # S'assurer que pesee_reference correspond bien
                if analyse_qualite_data.get('pesee_reference') != instance.reference:
                    # Corriger la référence si nécessaire
                    analyse_qualite_data['pesee_reference'] = instance.reference
        
        return attach_global_sequence_to_reference(representation)
    
    class Meta:
        model = Pesee
        fields = [
            'id', 'reference', 'date_heure', 'statut', 'statut_display',
            'sequence_generale', 'sequence_annuelle', 'sequence_mensuelle', 'sequence_journaliere',
            'type_pesee', 'type_pesee_display', 'processus', 'processus_display', 'poids_brut', 'poids_tare', 'poids_net',
            'heure_entree', 'heure_sortie', 'date_heure_premiere_pesee', 'date_heure_deuxieme_pesee',
            'observations', 'observations_finales',
            'duree_totale', 'provenance', 'connaissement', 'destination', 'magasin', 'numero_lot', 'lot',
            'numero_transfert', 'sticker', 'nb_sacs_declares', 'nb_sacs_sains',
            'nb_sacs_recond', 'nb_sacs_humides', 'nb_sacs_dechires', 'nb_sacs_rejetes',
            'nb_sacs_acceptes', 'poids_declares', 'poids_acceptes',
            # IDs des relations (pour la compatibilite)
            'camion', 'chauffeur', 'produit', 'fournisseur', 'agent', 'pont_bascule',
            'remorque', 'transporteur', 'client', 'exportateur', 'convoyeur', 'fiche',
            'campagne',
            # Champs pour les agents
            'agent_premiere_pesee', 'agent_analyse_qualite', 'agent_deuxieme_pesee',
            # Champs de compatibilite (noms simples)
            'camion_immatriculation', 'chauffeur_nom', 'produit_nom', 'fournisseur_nom',
            'agent_nom', 'pont_bascule_numéro', 'remorque_numero', 'transporteur_nom',
            'client_nom', 'exportateur_nom', 'convoyeur_nom', 'magasin_nom',
            'campagne_code', 'campagne_nom',
            # Noms des agents
            'agent_premiere_pesee_nom', 'agent_analyse_qualite_nom', 'agent_deuxieme_pesee_nom',
            # Objets complets des relations
            'camion_info', 'chauffeur_info', 'produit_info', 'fournisseur_info',
            'client_info', 'exportateur_info', 'transporteur_info', 'remorque_info',
            'convoyeur_info', 'magasin_info', 'fiche_info',
            # Relation avec l'analyse qualité
            'analyse_qualite',
            'created_at', 'updated_at'
        ]
    
class TicketSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele Ticket."""
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    
    class Meta:
        model = Ticket
        fields = [
            'id', 'reference', 'date_generation', 'format', 'contenu',
            'chemin_fichier', 'statut', 'statut_display', 'pesee',
            'pesee_reference', 'created_at', 'updated_at'
        ]
        read_only_fields = [
            'id', 'date_generation', 'contenu', 'chemin_fichier',
            'created_at', 'updated_at'
        ]


class TicketCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour creer un ticket."""
    
    class Meta:
        model = Ticket
        fields = ['reference', 'format', 'pesee']
    
    def validate_reference(self, value):
        """Verifier que la reference est unique."""
        if Ticket.objects.filter(reference=value).exists():
            raise serializers.ValidationError(
                "Un ticket avec cette reference existe deja."
            )
        return value


# Serialiseurs pour les filtres
class PeseeFilterSerializer(serializers.Serializer):
    """Serialiseur pour filtrer les pesees."""
    statut = serializers.ChoiceField(
        choices=StatutPesee.choices,
        required=False
    )
    camion = serializers.CharField(required=False)
    chauffeur = serializers.CharField(required=False)
    produit = serializers.CharField(required=False)
    fournisseur = serializers.CharField(required=False)
    pont_bascule = serializers.CharField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    
    def validate(self, attrs):
        """Valider les parametres de filtre."""
        date_from = attrs.get('date_from')
        date_to = attrs.get('date_to')
        
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError(
                "La date de debut doit etre anterieure a la date de fin."
            )
        
        return attrs


# Serialiseurs pour les enumerations
class StatutPeseeSerializer(serializers.Serializer):
    """Serialiseur pour les statuts de pesee."""
    value = serializers.CharField()
    display = serializers.CharField()


class TypeProduitSerializer(serializers.Serializer):
    """Serialiseur pour les types de produit."""
    value = serializers.CharField()
    display = serializers.CharField()


class RôleAgentSerializer(serializers.Serializer):
    """Serialiseur pour les roles d'agent."""
    value = serializers.CharField()
    display = serializers.CharField()


class StatutPontSerializer(serializers.Serializer):
    """Serialiseur pour les statuts de pont."""
    value = serializers.CharField()
    display = serializers.CharField()


# Serialiseurs existants (gardes pour la compatibilite)
class WeighingTicketSerializer(serializers.ModelSerializer):
    """
    Serializer for WeighingTicket model.
    """
    site_name = serializers.CharField(source='site.name', read_only=True)
    created_by_name = serializers.CharField(source='created_by.full_name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = WeighingTicket
        fields = [
            'id', 'reference', 'status', 'status_display', 'product', 'cooperative',
            'driver_name', 'truck_plate', 'lot_number', 'brut_weight', 'tare_weight',
            'net_weight', 'site', 'site_name', 'created_by', 'created_by_name',
            'created_at', 'updated_at', 'notes'
        ]
        read_only_fields = [
            'id', 'net_weight', 'created_at', 'updated_at', 'created_by'
        ]


class WeighingTicketCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating weighing tickets.
    """
    class Meta:
        model = WeighingTicket
        fields = [
            'reference', 'product', 'cooperative', 'driver_name', 'truck_plate',
            'lot_number', 'brut_weight', 'notes'
        ]
    
    def validate_reference(self, value):
        """
        Check if reference is unique.
        """
        if WeighingTicket.objects.filter(reference=value).exists():
            raise serializers.ValidationError(
                "Une reference avec ce code existe deja."
            )
        return value


class WeighingTicketUpdateSerializer(serializers.ModelSerializer):
    """
    Serializer for updating weighing tickets.
    """
    class Meta:
        model = WeighingTicket
        fields = [
            'status', 'tare_weight', 'notes'
        ]
    
    def validate(self, attrs):
        """
        Validate update constraints.
        """
        instance = self.instance
        
        # Check if ticket can be edited
        if not instance.can_edit:
            raise serializers.ValidationError(
                "Ce ticket ne peut plus etre modifie."
            )
        
        # Validate status transitions
        if 'status' in attrs:
            new_status = attrs['status']
            if new_status == 'COMPLET' and not attrs.get('tare_weight'):
                raise serializers.ValidationError(
                    "Le poids tare est requis pour marquer le ticket comme complet."
                )
        
        return attrs


class WeighingTicketListSerializer(serializers.ModelSerializer):
    """
    Serializer for listing weighing tickets.
    """
    site_name = serializers.CharField(source='site.name', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    
    class Meta:
        model = WeighingTicket
        fields = [
            'id', 'reference', 'status', 'status_display', 'product', 'cooperative',
            'driver_name', 'truck_plate', 'brut_weight', 'tare_weight', 'net_weight',
            'site_name', 'created_at'
        ]


class WeighingTicketFilterSerializer(serializers.Serializer):
    """
    Serializer for filtering weighing tickets.
    """
    status = serializers.ChoiceField(
        choices=WeighingTicket.STATUS_CHOICES,
        required=False
    )
    site = serializers.IntegerField(required=False)
    product = serializers.CharField(required=False)
    cooperative = serializers.CharField(required=False)
    truck_plate = serializers.CharField(required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    
    def validate(self, attrs):
        """
        Validate filter parameters.
        """
        date_from = attrs.get('date_from')
        date_to = attrs.get('date_to')
        
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError(
                "La date de debut doit etre anterieure a la date de fin."
            )
        
        return attrs

def _apply_workflow_lot_alias(validated_data):
    """Mappe le champ historique `lot` vers `numero_lot` sans changer le modèle."""
    lot = validated_data.pop('lot', None)
    if lot not in (None, '') and not validated_data.get('numero_lot'):
        validated_data['numero_lot'] = str(lot)
    return validated_data


# Nouveaux serialiseurs pour le workflow de pesee
class WeighingWorkflowSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele WeighingWorkflow."""
    workflow_status_display = serializers.CharField(source='get_workflow_status_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.SerializerMethodField()
    current_step_display = serializers.CharField(source='get_current_step_display', read_only=True)
    # Alias de contrat API : le modèle expose `numero_lot`, pas `lot`.
    lot = serializers.CharField(
        source='numero_lot',
        required=False,
        allow_blank=True,
        allow_null=True,
    )
    
    # Calculs automatiques
    net_weight_calculated = serializers.SerializerMethodField()
    step_statuses = serializers.SerializerMethodField()
    can_proceed_to_next = serializers.SerializerMethodField()
    
    class Meta:
        model = WeighingWorkflow
        fields = [
            'id', 'code', 'tenant_id', 'site_id', 'type_pesee', 'type_pesee_display',
            'vehicule', 'remorque', 'transporteur', 'chauffeur', 'provenance', 'connaissement',
            'destination', 'magasin', 'numero_lot', 'lot', 'client', 'fournisseur', 'exportateur',
            'numero_transfert', 'sticker', 'produit', 'gross_weight', 'tare_weight', 'net_weight',
            'current_step', 'current_step_display', 'workflow_status', 'workflow_status_display',
            'processus_display',
            'observations', 'gross_weight_at', 'gross_weight_user', 'quality_analysis_at',
            'quality_analysis_user', 'tare_weight_at', 'tare_weight_user', 'archived_at',
            'archived_by', 'created_at', 'updated_at', 'net_weight_calculated', 'step_statuses',
            'can_proceed_to_next'
        ]
        read_only_fields = ['id', 'code', 'created_at', 'updated_at', 'net_weight_calculated']
    
    def get_processus_display(self, obj) -> str:
        """Libellé de processus pour le contrat API existant."""
        getter = getattr(obj, 'get_processus_display', None)
        if callable(getter):
            return getter()
        return 'Standard'

    def get_net_weight_calculated(self, obj) -> float | None:
        """Calculer le poids net si brut et tare sont disponibles."""
        if obj.gross_weight and obj.tare_weight:
            return obj.gross_weight - obj.tare_weight
        return None
    
    def get_step_statuses(self, obj) -> dict:
        """Obtenir le statut de chaque etape."""
        return {
            'step_1': obj.get_step_status(1),
            'step_2': obj.get_step_status(2),
            'step_3': obj.get_step_status(3),
            'step_4': obj.get_step_status(4),
        }
    
    def get_can_proceed_to_next(self, obj) -> bool:
        """Verifier si on peut passer a l'etape suivante."""
        next_step = obj.current_step + 1
        if next_step <= 4:
            return obj.can_proceed_to_step(next_step)
        return False


class WeighingWorkflowCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la creation d'un workflow de pesee."""
    lot = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = WeighingWorkflow
        fields = [
            'tenant_id', 'site_id', 'type_pesee', 'vehicule', 'remorque', 'transporteur',
            'chauffeur', 'provenance', 'connaissement', 'destination', 'magasin', 'numero_lot', 'lot',
            'client', 'fournisseur', 'exportateur', 'numero_transfert', 'sticker', 'produit',
            'observations'
        ]
    
    def create(self, validated_data):
        """Creer un nouveau workflow avec un code unique."""
        import random
        import string
        
        validated_data = _apply_workflow_lot_alias(validated_data)
        
        # Generer un code unique
        while True:
            code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            if not WeighingWorkflow.objects.filter(code=code).exists():
                break
        
        validated_data['code'] = code
        validated_data['current_step'] = 1
        validated_data['workflow_status'] = 'DRAFT'
        
        return super().create(validated_data)


class WeighingWorkflowUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la mise a jour d'un workflow de pesee."""
    lot = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    
    class Meta:
        model = WeighingWorkflow
        fields = [
            'type_pesee', 'vehicule', 'remorque', 'transporteur', 'chauffeur', 'provenance',
            'connaissement', 'destination', 'magasin', 'numero_lot', 'lot', 'client', 'fournisseur',
            'exportateur', 'numero_transfert', 'sticker', 'produit', 'observations'
        ]

    def update(self, instance, validated_data):
        validated_data = _apply_workflow_lot_alias(validated_data)
        return super().update(instance, validated_data)


class WeighingWorkflowListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les workflows de pesee."""
    workflow_status_display = serializers.CharField(source='get_workflow_status_display', read_only=True)
    type_pesee_display = serializers.CharField(source='get_type_pesee_display', read_only=True)
    processus_display = serializers.SerializerMethodField()
    
    class Meta:
        model = WeighingWorkflow
        fields = [
            'id', 'code', 'type_pesee', 'type_pesee_display', 'processus_display',
            'vehicule', 'produit',
            'workflow_status', 'workflow_status_display', 'current_step', 'gross_weight',
            'tare_weight', 'net_weight', 'created_at'
        ]

    def get_processus_display(self, obj) -> str:
        """Libellé de processus pour le contrat API existant."""
        getter = getattr(obj, 'get_processus_display', None)
        if callable(getter):
            return getter()
        return 'Standard'


class WeighingAnalysisSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele WeighingAnalysis."""
    quality_status_display = serializers.CharField(source='get_quality_status_display', read_only=True)
    workflow_code = serializers.CharField(source='workflow.code', read_only=True)
    
    class Meta:
        model = WeighingAnalysis
        fields = [
            'id', 'workflow', 'workflow_code', 'nb_sacs_declares', 'nb_sacs_sains',
            'nb_sacs_recond', 'nb_sacs_humides', 'nb_sacs_dechires', 'observations',
            'quality_parameters', 'quality_score', 'quality_status', 'quality_status_display',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'workflow', 'workflow_code', 'quality_score', 'quality_status', 'created_at', 'updated_at']


class WeighingAnalysisCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la creation d'une analyse qualite."""
    
    class Meta:
        model = WeighingAnalysis
        fields = [
            'workflow', 'nb_sacs_declares', 'nb_sacs_sains', 'nb_sacs_recond',
            'nb_sacs_humides', 'nb_sacs_dechires', 'observations', 'quality_parameters'
        ]
    
    def create(self, validated_data):
        """Creer l'analyse et mettre a jour le workflow."""
        analysis = super().create(validated_data)
        
        # Calculer le score et le statut
        analysis.calculate_quality_score()
        analysis.determine_quality_status()
        
        # Mettre a jour le workflow
        workflow = analysis.workflow
        workflow.workflow_status = 'QUALITY_ANALYSIS_SAVED'
        workflow.quality_analysis_at = timezone.now()
        workflow.quality_analysis_user = self.context['request'].user
        workflow.save()
        
        return analysis


class WeighingStepSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modele WeighingStep."""
    step_number_display = serializers.CharField(source='get_step_number_display', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    workflow_code = serializers.CharField(source='workflow.code', read_only=True)
    user_name = serializers.SerializerMethodField()
    
    class Meta:
        model = WeighingStep
        fields = [
            'id', 'workflow', 'workflow_code', 'step_number', 'step_number_display',
            'step_name', 'status', 'status_display', 'step_data', 'is_validated',
            'validation_errors', 'started_at', 'completed_at', 'user', 'user_name',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'workflow', 'workflow_code', 'created_at', 'updated_at']
    
    def get_user_name(self, obj) -> str | None:
        """Obtenir le nom de l'utilisateur."""
        if obj.user:
            return f"{obj.user.first_name} {obj.user.last_name}".strip() or obj.user.username
        return None


class WeighingStepCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la creation d'une etape."""
    
    class Meta:
        model = WeighingStep
        fields = ['workflow', 'step_number', 'step_name']


class WeighingWorkflowStepSerializer(serializers.ModelSerializer):
    """Serialiseur pour gerer les etapes d'un workflow."""
    steps = WeighingStepSerializer(many=True, read_only=True)
    current_step_info = serializers.SerializerMethodField()
    
    class Meta:
        model = WeighingWorkflow
        fields = [
            'id', 'code', 'current_step', 'workflow_status', 'steps', 'current_step_info'
        ]
    
    def get_current_step_info(self, obj) -> dict | None:
        """Obtenir les informations de l'etape actuelle."""
        try:
            current_step = obj.steps.get(step_number=obj.current_step)
            return WeighingStepSerializer(current_step).data
        except WeighingStep.DoesNotExist:
            return None


# Serialiseurs pour les actions specifiques
class GrossWeightSaveSerializer(serializers.Serializer):
    """Serialiseur pour sauvegarder le poids brut."""
    weight = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text=_('Poids brut en kg')
    )
    observations = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text=_('Observations sur la pesee')
    )


class QualityAnalysisSaveSerializer(serializers.Serializer):
    """Serialiseur pour sauvegarder l'analyse qualite."""
    nb_sacs_declares = serializers.IntegerField(
        min_value=0,
        help_text=_('Nombre de sacs declares')
    )
    nb_sacs_sains = serializers.IntegerField(
        min_value=0,
        help_text=_('Nombre de sacs sains')
    )
    nb_sacs_recond = serializers.IntegerField(
        min_value=0,
        help_text=_('Nombre de sacs reconditionnes')
    )
    nb_sacs_humides = serializers.IntegerField(
        min_value=0,
        help_text=_('Nombre de sacs humides')
    )
    nb_sacs_dechires = serializers.IntegerField(
        min_value=0,
        help_text=_('Nombre de sacs dechires')
    )
    observations = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text=_('Observations sur la qualite')
    )
    quality_parameters = serializers.JSONField(
        required=False,
        default=dict,
        help_text=_('Parametres de qualite au format JSON')
    )


class TareWeightSaveSerializer(serializers.Serializer):
    """Serialiseur pour sauvegarder le poids tare."""
    weight = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
        help_text=_('Poids tare en kg')
    )
    observations = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text=_('Observations sur la pesee tare')
    )


class WorkflowArchiveSerializer(serializers.Serializer):
    """Serialiseur pour archiver un workflow."""
    should_archive = serializers.BooleanField(
        help_text=_('Si le workflow doit etre archive')
    )
    archive_reason = serializers.CharField(
        required=False,
        allow_blank=True,
        help_text=_('Raison de l\'archivage')
    )


# Serialiseurs pour les reponses d'API
class WeighingWorkflowResponseSerializer(serializers.Serializer):
    """Serialiseur pour les reponses d'API du workflow."""
    success = serializers.BooleanField()
    message = serializers.CharField()
    data = WeighingWorkflowSerializer()
    workflow_id = serializers.UUIDField()
    current_step = serializers.IntegerField()
    can_proceed_to_next = serializers.BooleanField()


class WeighingStepResponseSerializer(serializers.Serializer):
    """Serialiseur pour les reponses d'API des etapes."""
    success = serializers.BooleanField()
    message = serializers.CharField()
    step_number = serializers.IntegerField()
    step_status = serializers.CharField()
    workflow_status = serializers.CharField()
    can_proceed_to_next = serializers.BooleanField()


class MagasinListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les magasins."""
    type_magasin_display = serializers.CharField(source='get_type_magasin_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    site_nom = serializers.CharField(source='site.nom', read_only=True)
    adresse_complete = serializers.SerializerMethodField()
    coordonnees_gps = serializers.SerializerMethodField()
    produits_acceptes_noms = serializers.SerializerMethodField()
    
    class Meta:
        model = Magasin
        fields = [
            'id', 'nom', 'code', 'type_magasin', 'type_magasin_display',
            'adresse', 'ville', 'region', 'pays', 'code_postal', 'adresse_complete',
            'latitude', 'longitude', 'coordonnees_gps',
            'capacite_maximale', 'surface', 'hauteur',
            'equipements', 'installations',
            'responsable_nom', 'responsable_telephone', 'responsable_email',
            'statut', 'statut_display', 'est_operational',
            'horaires_ouverture', 'site', 'site_nom',
            'produits_acceptes', 'produits_acceptes_noms',
            'notes', 'created_at', 'updated_at'
        ]
    
    def get_adresse_complete(self, obj) -> str:
        """Retourne l'adresse complete du magasin."""
        parts = [obj.adresse, obj.ville, obj.region, obj.pays]
        return ', '.join(filter(None, parts))
    
    def get_coordonnees_gps(self, obj) -> str | None:
        """Retourne les coordonnees GPS si disponibles."""
        if obj.latitude and obj.longitude:
            return f"{obj.latitude}, {obj.longitude}"
        return None
    
    def get_produits_acceptes_noms(self, obj) -> list[str]:
        """Retourne la liste des noms des produits acceptes."""
        return [produit.nom for produit in obj.produits_acceptes.all()]


class ConvoyeurListSerializer(serializers.ModelSerializer):
    """Serialiseur pour lister les convoyeurs."""
    type_identification_display = serializers.CharField(source='get_type_identification_display', read_only=True)
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    niveau_acces_display = serializers.CharField(source='get_niveau_acces_display', read_only=True)
    camion_attache_info = serializers.SerializerMethodField()
    nom_complet_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Convoyeur
        fields = [
            'id', 'nom', 'prenom', 'nom_complet', 'nom_complet_display',
            'numero_identification', 'type_identification', 'type_identification_display',
            'telephone', 'telephone_secondaire', 'email',
            'adresse', 'ville',
            'entreprise', 'fonction', 'numero_badge',
            'statut', 'statut_display', 'est_autorise',
            'camion_attache', 'camion_attache_info',
            'niveau_acces', 'niveau_acces_display', 'zones_autorisees',
            'certifications', 'formations', 'date_derniere_formation',
            'nombre_accompagnements', 'date_dernier_accompagnement',
            'notes', 'observations_securite',
            'created_at', 'updated_at'
        ]
    
    def get_nom_complet_display(self, obj) -> str:
        """Retourne le nom complet formate."""
        return obj.nom_complet or f"{obj.prenom} {obj.nom}"
    
    def get_camion_attache_info(self, obj) -> dict | None:
        """Retourne les informations du camion attache."""
        if obj.camion_attache:
            return {
                'id': obj.camion_attache.id,
                'immatriculation': obj.camion_attache.immatriculation,
                'marque': obj.camion_attache.marque,
                'modele': obj.camion_attache.modele
            }
        return None


class AnalyseQualiteCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour creer une analyse qualite."""
    
    class Meta:
        model = AnalyseQualite
        fields = [
            'pesee',
            # Nouveaux champs
            'grainnage', 'refraction_sacherie', 'humidite', 'quality', 'quality_level',
            # Anciens champs (pour compatibilite)
            'moisture', 'proteins', 'quality_numbers', 'refraction_hum', 'refraction_qlt', 'hectoliter_weight',
            'impurities', 'broken_grains', 'germinated_grains',
            # Champs communs
            'quality_decision', 'observations'
        ]
    
    def create(self, validated_data):
        """Creer une analyse qualite avec calcul automatique du score."""
        # VALIDATION: Ne pas créer d'analyse qualité si aucun champ significatif n'est rempli
        # Vérifier qu'au moins un champ de données réelles est fourni
        grainnage = validated_data.get('grainnage')
        humidite = validated_data.get('humidite')
        quality = validated_data.get('quality')
        quality_level = validated_data.get('quality_level')
        quality_decision = validated_data.get('quality_decision')
        
        has_valid_data = (
            (grainnage and isinstance(grainnage, str) and grainnage.strip() != '') or
            (humidite is not None and humidite != 0) or
            (quality is not None and quality != 0) or
            (quality_level and isinstance(quality_level, str) and quality_level.strip() != '') or
            (quality_decision and isinstance(quality_decision, str) and quality_decision.strip() != '')
        )
        
        if not has_valid_data:
            raise serializers.ValidationError(
                "Impossible de créer une analyse qualité sans données. "
                "Au moins un des champs suivants doit être rempli: grainnage, humidite, quality, quality_level, quality_decision."
            )
        
        # Ajouter l'utilisateur qui effectue l'analyse
        validated_data['analysed_by'] = self.context['request'].user
        
        # Creer l'instance
        instance = super().create(validated_data)
        
        # Calculer et sauvegarder le score de qualite
        instance.quality_score = instance.calculate_quality_score()
        instance.save()
        
        return instance


class EmailSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(read_only=True)
    recipients_count = serializers.IntegerField(read_only=True)
    pesee_code = serializers.CharField(source='pesee.code', read_only=True)
    
    class Meta:
        model = Email
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'sent_at')

class EmailCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Email
        fields = [
            'pesee', 'recipients', 'cc', 'bcc', 'subject', 
            'message', 'pdf_filename', 'pdf_content'
        ]

class EmailSendSerializer(serializers.Serializer):
    weighing_id = serializers.IntegerField()
    recipients = serializers.ListField(
        child=serializers.EmailField(),
        allow_empty=False
    )
    cc = serializers.ListField(
        child=serializers.EmailField(),
        allow_empty=True,
        required=False
    )
    bcc = serializers.ListField(
        child=serializers.EmailField(),
        allow_empty=True,
        required=False
    )
    subject = serializers.CharField(max_length=255)
    message = serializers.CharField()
    pdf_content = serializers.CharField()
    pdf_filename = serializers.CharField(max_length=255)


class CompleteWeighingSerializer(serializers.Serializer):
    """Serialiseur pour achever une pesee."""
    weighing_id = serializers.IntegerField()
    final_observations = serializers.CharField(required=False, allow_blank=True)
    complete_reason = serializers.CharField(
        max_length=100,
        required=False,
        allow_blank=True,
        help_text="Raison de l'achèvement de la pesée"
    )


class AutocompleteValueSerializer(serializers.ModelSerializer):
    """Serialiseur pour le modèle AutocompleteValue."""
    type_display = serializers.CharField(source='get_type_display', read_only=True)
    
    class Meta:
        model = AutocompleteValue
        fields = [
            'id', 'type', 'type_display', 'value', 'tenant', 'site',
            'created_by', 'usage_count', 'last_used_at', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'usage_count', 'last_used_at', 'created_at', 'updated_at']


class AutocompleteValueCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour créer une valeur d'autocomplétion."""
    
    class Meta:
        model = AutocompleteValue
        fields = ['type', 'value', 'tenant', 'site']
    
    def validate(self, attrs):
        """Valider que la valeur n'existe pas déjà pour ce type, tenant et site."""
        type_value = attrs.get('type')
        value = attrs.get('value')
        tenant = attrs.get('tenant')
        site = attrs.get('site')
        
        if not value or not value.strip():
            raise serializers.ValidationError("La valeur ne peut pas être vide.")
        
        # Normaliser la valeur (trim et case-insensitive)
        normalized_value = value.strip()
        
        # Vérifier l'unicité
        query = AutocompleteValue.objects.filter(
            type=type_value,
            value__iexact=normalized_value
        )
        
        # Filtrer par tenant si spécifié
        if tenant:
            query = query.filter(tenant=tenant)
        else:
            query = query.filter(tenant__isnull=True)
        
        # Filtrer par site si spécifié
        if site:
            query = query.filter(site=site)
        else:
            query = query.filter(site__isnull=True)
        
        if query.exists():
            # Si la valeur existe déjà, incrémenter son compteur d'utilisation
            existing = query.first()
            existing.increment_usage()
            raise serializers.ValidationError(
                "Cette valeur existe déjà. Elle a été mise à jour avec succès."
            )
        
        # Normaliser la valeur avant sauvegarde
        attrs['value'] = normalized_value
        return attrs
    
    def create(self, validated_data):
        """Créer une nouvelle valeur d'autocomplétion."""
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            validated_data['created_by'] = request.user
        
        # Définir tenant et site depuis la requête si non fournis
        if not validated_data.get('tenant') and hasattr(request, 'active_tenant'):
            validated_data['tenant'] = request.active_tenant
        
        if not validated_data.get('site') and hasattr(request, 'active_site'):
            validated_data['site'] = request.active_site
        
        return super().create(validated_data)


# Serializers pour les statistiques
class StatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques generales des pesees"""
    total_pesees = serializers.IntegerField()
    pesees_en_cours = serializers.IntegerField()
    pesees_completees = serializers.IntegerField()
    pesees_refoulees = serializers.IntegerField()
    pesees_en_attente = serializers.IntegerField()
    # Totaux/moyennes agrégés peuvent dépasser le max_digits d'une pesée unitaire (10).
    poids_total_brut = serializers.DecimalField(max_digits=16, decimal_places=2, allow_null=True, required=False)
    poids_total_net = serializers.DecimalField(max_digits=16, decimal_places=2, allow_null=True, required=False)
    poids_moyen_brut = serializers.DecimalField(max_digits=16, decimal_places=2, allow_null=True, required=False)
    poids_moyen_net = serializers.DecimalField(max_digits=16, decimal_places=2, allow_null=True, required=False)


class TimeSeriesDataSerializer(serializers.Serializer):
    """Serializer pour les donnees de serie temporelle"""
    date = serializers.DateField()
    total = serializers.IntegerField()
    completed = serializers.IntegerField()
    rejected = serializers.IntegerField()
    in_progress = serializers.IntegerField()
    weight_total = serializers.DecimalField(max_digits=10, decimal_places=2)


class ProductStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par produit"""
    produit_nom = serializers.CharField()
    produit_type = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class ClientStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par client"""
    client_nom = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class DriverStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par chauffeur"""
    chauffeur_nom = serializers.CharField()
    chauffeur_prenom = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class VehicleStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par vehicule"""
    camion_immatriculation = serializers.CharField()
    camion_marque = serializers.CharField()
    camion_modele = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class SupplierStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par fournisseur"""
    fournisseur_nom = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class TransporterStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par transporteur"""
    transporteur_nom = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class ExporterStatisticsSerializer(serializers.Serializer):
    """Serializer pour les statistiques par exportateur"""
    exportateur_nom = serializers.CharField()
    total_pesees = serializers.IntegerField()
    poids_total = serializers.DecimalField(max_digits=10, decimal_places=2)
    poids_moyen = serializers.DecimalField(max_digits=10, decimal_places=2)
    taux_completion = serializers.DecimalField(max_digits=5, decimal_places=2)


class ReportDataSerializer(serializers.Serializer):
    """Serializer pour les donnees de rapport personnalise"""
    title = serializers.CharField()
    description = serializers.CharField()
    data_type = serializers.CharField()
    filters = serializers.DictField()
    chart_type = serializers.CharField()
    data = serializers.JSONField()  # Accepte dict ou list


class PredefinedReportSerializer(serializers.Serializer):
    """Serializer pour les rapports predefinis"""
    id = serializers.CharField()
    name = serializers.CharField()
    description = serializers.CharField()
    category = serializers.CharField()
    data = serializers.DictField()
    created_at = serializers.DateTimeField()
    updated_at = serializers.DateTimeField()


class RefoulementSerializer(serializers.ModelSerializer):
    """Serializer pour le modèle Refoulement."""
    
    agent_refoulement_nom = serializers.CharField(source='agent_refoulement.get_full_name', read_only=True)
    agent_refoulement_username = serializers.CharField(source='agent_refoulement.username', read_only=True)
    pesee_code = serializers.CharField(source='pesee.reference', read_only=True)
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    motifs_display = serializers.CharField(read_only=True)
    date_refoulement_display = serializers.SerializerMethodField()
    motifs = serializers.SerializerMethodField()
    
    class Meta:
        model = Refoulement
        fields = [
            'id', 'pesee', 'pesee_code', 'pesee_reference', 'numero_refoulement',
            'motifs', 'motifs_display', 'observations', 'agent_refoulement',
            'agent_refoulement_nom', 'agent_refoulement_username',
            'date_refoulement', 'date_refoulement_display', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'numero_refoulement', 'date_refoulement', 'created_at', 'updated_at']
    
    def get_date_refoulement_display(self, obj) -> str | None:
        """Retourne la date de refoulement formatée."""
        if obj.date_refoulement:
            return obj.date_refoulement.strftime('%d/%m/%Y %H:%M')
        return None
    
    def get_motifs(self, obj) -> list:
        """Enrichit les motifs avec leurs informations complètes."""
        if not obj.motifs:
            return []
        
        # Si les motifs sont déjà des objets complets (dict avec libelle/description), les retourner tels quels
        if isinstance(obj.motifs, list) and len(obj.motifs) > 0:
            first_motif = obj.motifs[0]
            if isinstance(first_motif, dict) and ('libelle' in first_motif or 'description' in first_motif):
                # Les motifs sont déjà enrichis, les retourner tels quels
                return obj.motifs
        
        try:
            from settings.models import PbSettings
            
            # Utiliser un cache en mémoire (variable de classe) pour éviter de charger les motifs à chaque fois
            if not hasattr(RefoulementSerializer, '_motifs_cache'):
                RefoulementSerializer._motifs_cache = {}
                RefoulementSerializer._motifs_cache_time = None
            
            # Recharger le cache toutes les 5 minutes
            import time
            current_time = time.time()
            if (RefoulementSerializer._motifs_cache_time is None or 
                current_time - RefoulementSerializer._motifs_cache_time > 300):
                # Récupérer tous les motifs disponibles
                all_motifs = PbSettings.get_setting('motif_refoulee')
                
                if isinstance(all_motifs, list):
                    # Créer un dictionnaire pour accès rapide par ID
                    motifs_dict = {}
                    for motif in all_motifs:
                        if isinstance(motif, dict):
                            motif_id = motif.get('id') or motif.get('code') or str(motif.get('libelle', ''))
                            motifs_dict[str(motif_id)] = motif
                    RefoulementSerializer._motifs_cache = motifs_dict
                    RefoulementSerializer._motifs_cache_time = current_time
                else:
                    # Si pas de motifs, retourner les motifs tels quels
                    return obj.motifs
            
            motifs_dict = RefoulementSerializer._motifs_cache
            
            # Enrichir les motifs sélectionnés avec leurs détails complets
            enriched_motifs = []
            for motif_id in obj.motifs:
                motif_id_str = str(motif_id)
                
                if isinstance(motif_id, dict):
                    # Si c'est déjà un objet complet, l'utiliser tel quel
                    enriched_motifs.append(motif_id)
                elif motif_id_str in motifs_dict:
                    # Enrichir avec les détails complets
                    motif_data = motifs_dict[motif_id_str].copy()
                    
                    # S'assurer que toutes les propriétés nécessaires sont présentes
                    # Remplacer les underscores par des espaces dans le libellé
                    libelle_raw = motif_data.get('libelle') or motif_data.get('nom') or motif_data.get('name') or motif_id_str
                    libelle_cleaned = libelle_raw.replace('_', ' ') if isinstance(libelle_raw, str) else libelle_raw
                    
                    criticite_raw = motif_data.get('criticite') or motif_data.get('criticité') or ''
                    # Ne pas utiliser "Non défini" comme valeur par défaut, utiliser une chaîne vide
                    criticite_cleaned = criticite_raw if criticite_raw and criticite_raw != 'Non défini' else ''
                    
                    enriched_motif = {
                        'id': motif_id_str,
                        'libelle': libelle_cleaned,
                        'nom': motif_data.get('nom') or libelle_cleaned or motif_data.get('name') or motif_id_str,
                        'description': motif_data.get('description') or motif_data.get('desc') or '',
                        'categorie': motif_data.get('categorie') or motif_data.get('category') or '',
                        'criticite': criticite_cleaned,
                        'code': motif_data.get('code') or motif_id_str
                    }
                    enriched_motifs.append(enriched_motif)
                else:
                    # Si le motif n'est pas trouvé, créer un objet minimal
                    enriched_motifs.append({
                        'id': motif_id_str,
                        'libelle': motif_id_str.replace('_', ' '),
                        'nom': motif_id_str.replace('_', ' '),
                        'description': '',
                        'categorie': '',
                        'criticite': '',
                        'code': motif_id_str
                    })
            
            return enriched_motifs
        except Exception as e:
            # En cas d'erreur, retourner les motifs tels quels
            return obj.motifs


class RefoulementCreateSerializer(serializers.ModelSerializer):
    """Serializer pour la création d'un refoulement."""
    
    class Meta:
        model = Refoulement
        fields = ['pesee', 'motifs', 'observations']
    
    def validate_motifs(self, value):
        """Valider que les motifs sont une liste non vide."""
        if not isinstance(value, list) or len(value) == 0:
            raise serializers.ValidationError("Au moins un motif doit être sélectionné.")
        return value
    
    def create(self, validated_data):
        """Créer un refoulement et mettre à jour le statut de la pesée."""
        from django.db import transaction
        from django.contrib.auth import get_user_model
        
        User = get_user_model()
        
        with transaction.atomic():
            # Récupérer l'utilisateur ou créer un utilisateur par défaut pour les tests
            user = self.context.get('request', {}).user
            if not user or not user.is_authenticated:
                # Pour les tests, utiliser le premier utilisateur disponible
                user = User.objects.first()
                if not user:
                    # Créer un utilisateur de test si aucun n'existe
                    user = User.objects.create_user(
                        username='test_user',
                        email='test@example.com',
                        first_name='Test',
                        last_name='User'
                    )
            
            # Créer le refoulement
            refoulement = Refoulement.objects.create(
                **validated_data,
                agent_refoulement=user
            )
            
            # Mettre à jour le statut de la pesée
            pesee = refoulement.pesee
            pesee.statut = StatutPesee.REFOULEE
            pesee.save()
            
            return refoulement


class RefoulementListSerializer(serializers.ModelSerializer):
    """Serializer pour la liste des refoulements."""
    
    agent_refoulement_nom = serializers.CharField(source='agent_refoulement.get_full_name', read_only=True)
    pesee_code = serializers.CharField(source='pesee.reference', read_only=True)
    pesee_reference = serializers.CharField(source='pesee.reference', read_only=True)
    motifs_display = serializers.CharField(read_only=True)
    date_refoulement_display = serializers.SerializerMethodField()
    
    class Meta:
        model = Refoulement
        fields = [
            'id', 'pesee_code', 'pesee_reference', 'numero_refoulement',
            'motifs_display', 'agent_refoulement_nom', 'date_refoulement_display'
        ]
    
    def get_date_refoulement_display(self, obj) -> str | None:
        """Retourne la date de refoulement formatée."""
        if obj.date_refoulement:
            return obj.date_refoulement.strftime('%d/%m/%Y %H:%M')
        return None


# ---------------------------------------------------------------------------
# Campagnes agricoles
# ---------------------------------------------------------------------------


class CampagneEvenementSerializer(serializers.ModelSerializer):
    type_evenement_display = serializers.CharField(
        source='get_type_evenement_display', read_only=True
    )
    auteur_nom = serializers.SerializerMethodField()

    class Meta:
        model = CampagneEvenement
        fields = [
            'id', 'type_evenement', 'type_evenement_display', 'message',
            'metadata', 'auteur', 'auteur_nom', 'created_at',
        ]
        read_only_fields = fields

    def get_auteur_nom(self, obj) -> str | None:
        if not obj.auteur:
            return None
        full = obj.auteur.get_full_name()
        return full or obj.auteur.email


class CampagneListSerializer(serializers.ModelSerializer):
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    perimetre = serializers.SerializerMethodField()
    sites_ids = serializers.PrimaryKeyRelatedField(
        source='sites', many=True, read_only=True
    )
    sites_noms = serializers.SerializerMethodField()
    est_active = serializers.BooleanField(read_only=True)
    accepte_operations = serializers.BooleanField(read_only=True)
    produits_count = serializers.SerializerMethodField()
    pesees_count = serializers.SerializerMethodField()

    class Meta:
        model = Campagne
        fields = [
            'id', 'code', 'nom', 'description', 'statut', 'statut_display',
            'date_debut_prevue', 'date_fin_prevue',
            'date_ouverture_reelle', 'date_cloture_reelle',
            'tonnage_objectif_kg', 'tenant',
            'tous_les_sites', 'sites_ids', 'sites_noms', 'perimetre',
            'est_active', 'accepte_operations',
            'produits_count', 'pesees_count',
            'created_at', 'updated_at',
        ]

    def get_produits_count(self, obj) -> int:
        return obj.produits.count()

    def get_pesees_count(self, obj) -> int:
        return obj.pesees.count()

    def get_perimetre(self, obj) -> str:
        return obj.perimetre_label()

    def get_sites_noms(self, obj) -> list[str]:
        if obj.tous_les_sites:
            return []
        return list(obj.sites.values_list('name', flat=True))


class CampagneSiteBriefSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    code = serializers.CharField()
    name = serializers.CharField()


class CampagneSerializer(serializers.ModelSerializer):
    statut_display = serializers.CharField(source='get_statut_display', read_only=True)
    perimetre = serializers.SerializerMethodField()
    sites_ids = serializers.PrimaryKeyRelatedField(
        source='sites',
        many=True,
        queryset=SiteMgmt.objects.all(),
        required=False,
    )
    sites_detail = serializers.SerializerMethodField()
    produits_ids = serializers.PrimaryKeyRelatedField(
        source='produits',
        many=True,
        queryset=Produit.objects.all(),
        required=False,
    )
    produits_detail = ProduitListSerializer(source='produits', many=True, read_only=True)
    evenements = CampagneEvenementSerializer(many=True, read_only=True)
    stats = serializers.SerializerMethodField()
    created_by_nom = serializers.SerializerMethodField()
    est_active = serializers.BooleanField(read_only=True)
    accepte_operations = serializers.BooleanField(read_only=True)
    multi_sites = serializers.BooleanField(write_only=True, required=False, default=False)
    tenant_id_write = serializers.IntegerField(
        source='tenant_id', write_only=True, required=False, allow_null=True
    )

    class Meta:
        model = Campagne
        fields = [
            'id', 'code', 'nom', 'description', 'statut', 'statut_display',
            'date_debut_prevue', 'date_fin_prevue',
            'date_ouverture_reelle', 'date_cloture_reelle',
            'tonnage_objectif_kg', 'motif_cloture', 'notes',
            'tenant', 'tenant_id_write',
            'tous_les_sites', 'sites_ids', 'sites_detail', 'perimetre',
            'produits_ids', 'produits_detail',
            'est_active', 'accepte_operations',
            'evenements', 'stats',
            'multi_sites',
            'created_by', 'created_by_nom',
            'created_at', 'updated_at',
        ]
        read_only_fields = [
            'id', 'statut', 'date_ouverture_reelle', 'date_cloture_reelle',
            'motif_cloture', 'tenant', 'created_by', 'created_at', 'updated_at',
        ]

    def get_stats(self, obj) -> dict:
        from weighing.services.campagne_service import stats_campagne
        return stats_campagne(obj)

    def get_created_by_nom(self, obj) -> str | None:
        if not obj.created_by:
            return None
        full = obj.created_by.get_full_name()
        return full or obj.created_by.email

    def get_perimetre(self, obj) -> str:
        return obj.perimetre_label()

    def get_sites_detail(self, obj) -> list[dict]:
        if obj.tous_les_sites:
            return []
        return [
            {'id': s.id, 'code': s.code, 'name': s.name}
            for s in obj.sites.all()
        ]

    def validate(self, attrs):
        debut = attrs.get('date_debut_prevue') or getattr(self.instance, 'date_debut_prevue', None)
        fin = attrs.get('date_fin_prevue') or getattr(self.instance, 'date_fin_prevue', None)
        if debut and fin and fin < debut:
            raise serializers.ValidationError({
                'date_fin_prevue': 'La fin doit être postérieure au début.',
            })

        request = self.context.get('request')
        tenant = None
        if attrs.get('tenant_id'):
            try:
                tenant = TenantMgmt.objects.get(pk=attrs['tenant_id'])
            except TenantMgmt.DoesNotExist:
                raise serializers.ValidationError({'tenant_id_write': 'Tenant introuvable.'})
        elif self.instance:
            tenant = self.instance.tenant
        elif request and getattr(request, 'active_tenant', None):
            tenant = request.active_tenant

        multi = attrs.pop('multi_sites', None)
        sites = attrs.get('sites', None)

        # multi_sites=False (défaut) => tous les sites du tenant
        # multi_sites=True => sélection explicite obligatoire
        if multi is False:
            attrs['tous_les_sites'] = True
            attrs['sites'] = []
        elif multi is True:
            attrs['tous_les_sites'] = False
            if sites is None:
                sites = list(self.instance.sites.all()) if self.instance else []
            if len(sites) < 1:
                raise serializers.ValidationError({
                    'sites_ids': 'Sélectionnez au moins un site.',
                })
            attrs['sites'] = sites
        else:
            # Pas de flag : respecter tous_les_sites / sites fournis
            tous = attrs.get(
                'tous_les_sites',
                getattr(self.instance, 'tous_les_sites', True) if self.instance else True,
            )
            if tous:
                attrs['tous_les_sites'] = True
                attrs['sites'] = []
            elif sites is not None and len(sites) < 1:
                raise serializers.ValidationError({
                    'sites_ids': 'Sélectionnez au moins un site.',
                })

        # Valider que les sites appartiennent au tenant
        final_sites = attrs.get('sites')
        if final_sites is not None and tenant:
            bad = [s for s in final_sites if s.tenant_id != tenant.id]
            if bad:
                raise serializers.ValidationError({
                    'sites_ids': 'Tous les sites doivent appartenir au même tenant.',
                })

        return attrs

    def create(self, validated_data):
        validated_data.pop('multi_sites', None)
        tenant_id = validated_data.pop('tenant_id', None)
        sites = validated_data.pop('sites', [])
        produits = validated_data.pop('produits', [])
        if tenant_id and not validated_data.get('tenant'):
            validated_data['tenant'] = TenantMgmt.objects.get(pk=tenant_id)
        campagne = Campagne.objects.create(**validated_data)
        if not campagne.tous_les_sites and sites:
            campagne.sites.set(sites)
        if produits:
            campagne.produits.set(produits)
        return campagne

    def update(self, instance, validated_data):
        if instance.statut in (StatutCampagne.CLOTUREE, StatutCampagne.ARCHIVEE):
            raise serializers.ValidationError(
                'Impossible de modifier une campagne clôturée ou archivée.'
            )
        validated_data.pop('multi_sites', None)
        validated_data.pop('tenant_id', None)
        sites = validated_data.pop('sites', None)
        produits = validated_data.pop('produits', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()
        if instance.tous_les_sites:
            instance.sites.clear()
        elif sites is not None:
            instance.sites.set(sites)
        if produits is not None:
            instance.produits.set(produits)
        return instance


class CampagneCreateSerializer(CampagneSerializer):
    """Alias création — mêmes champs que CampagneSerializer."""

    class Meta(CampagneSerializer.Meta):
        pass


class CampagneActionSerializer(serializers.Serializer):
    motif = serializers.CharField(required=False, allow_blank=True, default='')
    forcer = serializers.BooleanField(required=False, default=False)
    message = serializers.CharField(required=False, allow_blank=True, default='')


class CampagneNoteSerializer(serializers.Serializer):
    message = serializers.CharField(required=True, allow_blank=False)


