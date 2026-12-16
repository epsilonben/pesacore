"""
Weighing models for Pesacore API.
"""
from django.db import models
from django.contrib.auth import get_user_model
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from django.conf import settings
from core.utils.validators import validate_weight, validate_reference, validate_plate_number, validate_cooperative_name
import uuid
from django.utils import timezone

User = get_user_model()


class StatutPesee(models.TextChoices):
    """Statuts possibles pour une pesee."""
    EN_COURS = 'EN_COURS', _('En cours')
    EN_ATTENTE_TARE = 'EN_ATTENTE_TARE', _('En attente de tare')
    BRUT_ENREGISTRE = 'BRUT_ENREGISTRE', _('Brut enregistre')
    TARE_ENREGISTREE = 'TARE_ENREGISTREE', _('Tare enregistree')
    COMPLETEE = 'COMPLETEE', _('Completee')
    ANNULEE = 'ANNULEE', _('Annulee')
    REFOULEE = 'REFOULEE', _('Refoulee')


class TypeProduit(models.TextChoices):
    """Types de produits supportes."""
    ANACARDE = 'ANACARDE', _('Anacarde')
    COTON = 'COTON', _('Coton')
    KARITE = 'KARITE', _('Karite')
    ARACHIDE = 'ARACHIDE', _('Arachide')
    CAFE = 'CAFE', _('Cafe')
    CACAO = 'CACAO', _('Cacao')
    BLE_TENDRE = 'BLE_TENDRE', _('Ble tendre')
    MAIS = 'MAIS', _('Mais')
    ORGE = 'ORGE', _('Orge')
    SOJA = 'SOJA', _('Soja')
    TOURNESOL = 'TOURNESOL', _('Tournesol')


class RôleAgent(models.TextChoices):
    """Roles des agents dans le systeme."""
    OPERATEUR = 'OPERATEUR', _('Operateur')
    AGENT_QUALITE = 'AGENT_QUALITE', _('Agent qualite')
    SUPERVISEUR = 'SUPERVISEUR', _('Superviseur')
    ADMINISTRATEUR = 'ADMINISTRATEUR', _('Administrateur')


class StatutPont(models.TextChoices):
    """Statuts du pont bascule."""
    OPERATIONNEL = 'OPERATIONNEL', _('Operationnel')
    MAINTENANCE = 'MAINTENANCE', _('En maintenance')
    ERREUR = 'ERREUR', _('Erreur')
    HORS_SERVICE = 'HORS_SERVICE', _('Hors service')


class Remorque(models.Model):
    """Modele pour les remorques."""
    immatriculation = models.CharField(
        _('Immatriculation'),
        max_length=20,
        blank=True,
        null=True,
        unique=True,
        help_text=_('Numero d\'immatriculation de la remorque (optionnel)')
    )
    marque = models.CharField(
        _('Marque'),
        max_length=50,
        blank=True,
        null=True,
        default='MAN',
        help_text=_('Marque de la remorque')
    )
    modele = models.CharField(
        _('Modèle'),
        max_length=50,
        default='TGM 26.440',
        blank=True,
        null=True,
        help_text=_('Modèle de la remorque')
    )
    capacite = models.DecimalField(
        _('Capacité'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Capacité en kg'),
        db_column='capacite'
    )
    proprietaire = models.CharField(
        _('Propriétaire'),
        max_length=100,
        null=True,
        blank=True,
        default='PESACORE',
        help_text=_('Nom du propriétaire de la remorque'),
        db_column='proprietaire'

    )
    longueur = models.DecimalField(
        _('Longueur'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Longueur en mètres')
    )
    largeur = models.DecimalField(
        _('Largeur'),
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text=_('Largeur en mètres')
    )
    hauteur = models.DecimalField(
        _('Hauteur'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Hauteur en mètres')
    )
    tare_theorique = models.DecimalField(
        _('Tare théorique'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids tare théorique en kg')
    )
    volume = models.DecimalField(
        _('Volume'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Volume calculé en m³')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('maintenance', _('En maintenance')),
            ('hors-service', _('Hors service')),
        ],
        default='actif',
        help_text=_('Statut de la remorque')
    )
    notes = models.TextField(
        _('Notes'),
        blank=True,
        null=True,
        help_text=_('Notes additionnelles sur la remorque')
    )
    camion_associe = models.ForeignKey(
        'Camion',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Camion associé'),
        help_text=_('Camion associé à cette remorque (optionnel)'),
        related_name='remorques_associees'
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de cette remorque')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où cette remorque est utilisée')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Remorque')
        verbose_name_plural = _('Remorques')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['immatriculation']),
            models.Index(fields=['marque']),
            models.Index(fields=['modele']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        immat = self.immatriculation if self.immatriculation else "Sans immatriculation"
        return f"{immat} - {self.marque or ''} {self.modele or ''}".strip()

    def calculer_volume(self):
        """Calculer le volume de la remorque."""
        if all([self.longueur, self.largeur, self.hauteur]):
            volume = self.longueur * self.largeur * self.hauteur
            self.volume = volume
            # Eviter la recursion en utilisant update() directement sur la base de donnees
            Remorque.objects.filter(id=self.id).update(volume=volume)
            return volume
        return None

    def save(self, *args, **kwargs):
        """Sauvegarder et calculer automatiquement le volume."""
        super().save(*args, **kwargs)
        # Eviter la recursion en ne calculant le volume que si necessaire
        if (self.longueur and self.largeur and self.hauteur and 
            (not self.volume or self.volume != self.longueur * self.largeur * self.hauteur)):
            self.calculer_volume()


class TypeVehicule(models.TextChoices):
    """Types de véhicules supportés."""
    VEHICULE = 'Vehicule', _('Véhicule')
    FOURCHETTE = 'Fourchette', _('Fourchette')
    TRICYCLE = 'Tricycle', _('Tricycle')
    VANETTE = 'Vanette', _('Vanette')
    AUTRE = 'Autre', _('Autre')


class Camion(models.Model):
    """Modele pour les camions."""
    immatriculation = models.CharField(
        _('Immatriculation'),
        max_length=20,
        unique=True,
        # validators=[validate_plate_number],  # Temporairement désactivé
        help_text=_('Numero d\'immatriculation du camion')
    )
    type_vehicule = models.CharField(
        _('Type de véhicule'),
        max_length=20,
        choices=TypeVehicule.choices,
        default=TypeVehicule.VEHICULE,
        help_text=_('Type de véhicule')
    )
    marque = models.CharField(
        _('Marque'),
        max_length=50,
        help_text=_('Marque du camion'),
        blank=True,
        null=True
    )
    modele = models.CharField(
        _('Modèle'),
        max_length=50,
        help_text=_('Modèle du camion'),
        db_column='modele',
        blank=True,
        null=True
    )
    capacite = models.DecimalField(
        _('Capacité'),
        max_digits=8,
        decimal_places=2,
        default=0.00,
        validators=[MinValueValidator(0)],
        help_text=_('Capacité de charge en kg'),
        db_column='capacite',
        blank=True,
        null=True
    )
    proprietaire = models.CharField(
        _('Propriétaire'),
        max_length=100,
        help_text=_('Nom du propriétaire du camion'),
        db_column='proprietaire',
        blank=True,
        null=True
    )
    tare_theorique = models.DecimalField(
        _('Tare théorique'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids tare théorique en kg')
    )
    derniere_pesee = models.DateTimeField(
        _('Dernière pesee'),
        null=True,
        blank=True,
        help_text=_('Date et heure de la dernière pesee')
    )
    nombre_passages = models.IntegerField(
        _('Nombre de passages'),
        default=0,
        help_text=_('Nombre total de passages sur le pont')
    )
    poids_tare_moyen = models.DecimalField(
        _('Poids tare moyen'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Poids tare moyen calculé en kg')
    )
    # La relation remorque a ete deplacee vers le modele Remorque
    # pour une meilleure gestion des associations
    
    # Champs multi-tenant
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce camion')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce camion est utilisé')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Camion')
        verbose_name_plural = _('Camions')
        ordering = ['immatriculation']
        indexes = [
            models.Index(fields=['immatriculation']),
            models.Index(fields=['derniere_pesee']),
        ]

    def __str__(self):
        return f"{self.immatriculation} - {self.marque} {self.modele}"

    def valider_immatriculation(self):
        """Valider le format de l'immatriculation."""
        return bool(self.immatriculation and len(self.immatriculation) >= 5)

    def calculer_tare_moyenne(self):
        """Calculer la tare moyenne basee sur l'historique."""
        from .models import Pesee
        pesees = Pesee.objects.filter(
            camion=self,
            statut=StatutPesee.COMPLETEE
        ).exclude(poids_tare__isnull=True)
        
        if pesees.exists():
            total_tare = sum(p.poids_tare for p in pesees)
            self.poids_tare_moyen = total_tare / pesees.count()
            self.save(update_fields=['poids_tare_moyen'])
        
        return self.poids_tare_moyen


class Chauffeur(models.Model):
    """Modele pour les chauffeurs."""
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        default='Dupont',
        help_text=_('Nom de famille du chauffeur')
    )
    prenom = models.CharField(
        _('Prenom'),
        max_length=100,
        default='Jean',
        help_text=_('Prenom du chauffeur')
    )
    permis = models.CharField(
        _('Numero de permis'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numero de permis de conduire')
    )
    telephone = models.CharField(
        _('Telephone'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numero de telephone du chauffeur')
    )
    email = models.EmailField(
        _('Email'),
        max_length=254,
        blank=True,
        null=True,
        help_text=_('Adresse email du chauffeur')
    )
    nombre_livraisons = models.IntegerField(
        _('Nombre de livraisons'),
        default=0,
        help_text=_('Nombre total de livraisons effectuees')
    )
    # Relation Many-to-Many avec les camions
    camions = models.ManyToManyField(
        'Camion',
        blank=True,
        related_name='chauffeurs',
        help_text=_('Camions que ce chauffeur peut conduire')
    )
    
    # Champs multi-tenant
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce chauffeur')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce chauffeur travaille')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Chauffeur')
        verbose_name_plural = _('Chauffeurs')
        ordering = ['nom', 'prenom']
        indexes = [
            models.Index(fields=['nom', 'prenom']),
            models.Index(fields=['permis']),
        ]

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    def valider_permis(self):
        """Valider le format du permis."""
        return bool(self.permis and len(self.permis) >= 8)


class Produit(models.Model):
    """Modele pour les produits."""
    code = models.CharField(
        _('Code'),
        max_length=20,
        unique=True,
        help_text=_('Code alphanumerique unique du produit')
    )
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom du produit')
    )
    type = models.CharField(
        _('Type'),
        max_length=20,
        null=True,
        blank=True,
        choices=TypeProduit.choices,
        help_text=_('Type de produit')
    )
    unite = models.CharField(
        _('Unite'),
        max_length=10,
        default='kg',
        null=True,
        blank=True,
        help_text=_('Unite de mesure du produit')
    )
    qualite_requise = models.BooleanField(
        _('Qualite requise'),
        default=True,  # Changé de False à True pour être cohérent avec le frontend
        help_text=_('Si le produit necessite une analyse qualite')
    )
    prix_unitaire = models.DecimalField(
        _('Prix unitaire'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Prix unitaire du produit')
    )
    categorie = models.CharField(
        _('Categorie'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('Categorie du produit')
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        null=True,
        help_text=_('Description detaillee du produit')
    )
    poids_moyen = models.DecimalField(
        _('Poids moyen'),
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text=_('Poids moyen du produit en kg')
    )
    conditionnement = models.ForeignKey(
        'Conditionnement',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Conditionnement'),
        help_text=_('Type de conditionnement principal')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('inactif', _('Inactif'))
        ],
        default='actif',
        help_text=_('Statut du produit')
    )
    
    # Champs multi-tenant
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce produit')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce produit est utilisé')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Produit')
        verbose_name_plural = _('Produits')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['nom']),
            models.Index(fields=['type']),
            models.Index(fields=['categorie']),
        ]

    def __str__(self):
        return f"{self.code} - {self.nom} ({self.get_type_display()})"

    def generate_code(self):
        """Generer un code alphanumerique unique pour le produit."""
        import random
        import string
        
        # Generer un code base sur le type et un nombre aleatoire
        type_prefix = self.type[:3].upper() if self.type else 'PRD'
        
        while True:
            # Generer 4 caracteres aleatoires (lettres et chiffres)
            random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
            code = f"{type_prefix}{random_part}"
            
            # Verifier l'unicite
            if not Produit.objects.filter(code=code).exists():
                return code

    def save(self, *args, **kwargs):
        """Sauvegarder le produit avec generation automatique du code si necessaire."""
        if not self.code:
            self.code = self.generate_code()
        super().save(*args, **kwargs)

    def necessite_analyse_qualite(self):
        """Verifier si le produit necessite une analyse qualite."""
        return self.qualite_requise


class Conditionnement(models.Model):
    """Modele pour les types de conditionnement/emballage."""
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom du conditionnement')
    )
    type = models.CharField(
        _('Type'),
        max_length=20,
        choices=[
            ('sac', _('Sac')),
            ('carton', _('Carton')),
            ('bidon', _('Bidon')),
            ('palette', _('Palette')),
            ('autre', _('Autre'))
        ],
        default='sac',
        help_text=_('Type de conditionnement')
    )
    capacite = models.DecimalField(
        _('Capacite'),
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Capacite du conditionnement')
    )
    unite = models.CharField(
        _('Unite'),
        max_length=10,
        choices=[
            ('kg', _('Kilogrammes (kg)')),
            ('g', _('Grammes (g)')),
            ('l', _('Litres (l)')),
            ('ml', _('Millilitres (ml)')),
            ('pieces', _('Pieces'))
        ],
        default='kg',
        help_text=_('Unite de mesure de la capacite')
    )
    dimensions = models.CharField(
        _('Dimensions'),
        max_length=100,
        blank=True,
        help_text=_('Dimensions du conditionnement (L x l x H)')
    )
    poids_tare = models.DecimalField(
        _('Poids de tare'),
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        null=True,
        blank=True,
        help_text=_('Poids du conditionnement vide en kg')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('inactif', _('Inactif'))
        ],
        default='actif',
        help_text=_('Statut du conditionnement')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce conditionnement')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce conditionnement est utilisé')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Conditionnement')
        verbose_name_plural = _('Conditionnements')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']),
            models.Index(fields=['type']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.nom} ({self.capacite} {self.unite})"

    def calculer_volume(self):
        """Calculer le volume approximatif du conditionnement."""
        if self.dimensions:
            try:
                # Format attendu: "L x l x H" (ex: "1.2 x 0.8 x 0.6")
                parts = self.dimensions.split('x')
                if len(parts) == 3:
                    longueur = float(parts[0].strip())
                    largeur = float(parts[1].strip())
                    hauteur = float(parts[2].strip())
                    return round(longueur * largeur * hauteur, 3)
            except (ValueError, IndexError):
                pass
        return None


class Fournisseur(models.Model):
    """Modele pour les fournisseurs."""
    code_supplier = models.CharField(
        _('Code Fournisseur'),
        max_length=50,
        help_text=_('Code unique du fournisseur')
    )
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom de la societe fournisseur')
    )
    adresse = models.TextField(
        _('Adresse'),
        blank=True,
        null=True,
        help_text=_('Adresse complete du fournisseur')
    )
    contact = models.CharField(
        _('Contact'),
        max_length=100,
        blank=True,
        null=True,
        help_text=_('Nom du contact principal')
    )
    email = models.EmailField(
        _('Email'),
        blank=True,
        null=True,
        help_text=_('Adresse email du fournisseur')
    )
    cooperative = models.CharField(
        _('Cooperative'),
        max_length=100,
        blank=True,
        null=True,
        validators=[validate_cooperative_name],
        help_text=_('Nom de la cooperative')
    )
    certifications = models.JSONField(
        _('Certifications'),
        default=list,
        blank=True,
        null=True,
        help_text=_('Liste des certifications du fournisseur')
    )
    
    # Champs multi-tenant
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce fournisseur')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce fournisseur opère')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Fournisseur')
        verbose_name_plural = _('Fournisseurs')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['code_supplier']),
            models.Index(fields=['nom']),
            models.Index(fields=['cooperative']),
        ]

    def __str__(self):
        return f"{self.code_supplier} - {self.nom}"

    def valider_certifications(self):
        """Valider les certifications du fournisseur."""
        return len(self.certifications) > 0





class Client(models.Model):
    """Modele pour les clients."""
    code_client = models.CharField(
        _('Code client'),
        max_length=20,
        unique=True,
        help_text=_('Code unique du client')
    )
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom de la societe cliente')
    )
    type = models.CharField(
        _('Type'),
        max_length=50,
        null=True,
        blank=True,
        choices=[
            ('agro-industrie', _('Agro-industrie')),
            ('commerce-international', _('Commerce international')),
            ('distribution-locale', _('Distribution locale')),
            ('export-specialise', _('Export specialise')),
            ('import-export', _('Import-Export')),
            ('particulier', _('Particulier')),
        ],
        help_text=_('Type de client')
    )
    adresse = models.TextField(
        _('Adresse'),
        blank=True,
        null=True,
        help_text=_('Adresse complete du client')
    )
    telephone = models.CharField(
        _('Telephone'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numero de telephone du client')
    )
    email = models.EmailField(
        _('Email'),
        blank=True,
        null=True,
        help_text=_('Adresse email du client')
    )
    secteur = models.CharField(
        _('Secteur d\'activité'),
        max_length=50,
        blank=True,
        null=True,
        choices=[
            ('cereales', _('Céréales')),
            ('legumineuses', _('Légumineuses')),
            ('oleagineux', _('Oléoagineux')),
            ('elevage', _('Élevage')),
            ('transformation', _('Transformation alimentaire')),
            ('distribution', _('Distribution')),
            ('autre', _('Autre')),
        ],
        help_text=_('Secteur d\'activite du client')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('inactif', _('Inactif')),
        ],
        default='actif',
        help_text=_('Statut du client')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce client')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce client est utilisé')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Client')
        verbose_name_plural = _('Clients')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']),
            models.Index(fields=['type']),
            models.Index(fields=['secteur']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.nom} - {self.get_type_display()}"


class Exportateur(models.Model):
    """Modele pour les exportateurs."""
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom de la societe exportatrice')
    )
    type = models.CharField(
        _('Type'),
        max_length=50,
        null=True,
        blank=True,
        choices=[
            ('entreprise-privee', _('Entreprise privee')),
            ('cooperative', _('Cooperative')),
            ('negociant', _('Negociant')),
            ('grossiste', _('Grossiste')),
            ('importateur', _('Importateur')),
            ('autre', _('Autre')),
        ],
        help_text=_('Type d\'exportateur')
    )
    adresse = models.TextField(
        _('Adresse'),
        blank=True,
        null=True,
        help_text=_('Adresse complète de l\'exportateur')
    )
    telephone = models.CharField(
        _('Telephone'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numero de telephone de l\'exportateur')
    )
    email = models.EmailField(
        _('Email'),
        blank=True,
        null=True,
        help_text=_('Adresse email de l\'exportateur')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('inactif', _('Inactif')),
        ],
        default='actif',
        help_text=_('Statut de l\'exportateur')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de cet exportateur')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où cet exportateur est utilisé')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Exportateur')
        verbose_name_plural = _('Exportateurs')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']),
            models.Index(fields=['type']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.nom} - {self.get_type_display()}"


class Transporteur(models.Model):
    """Modele pour les transporteurs."""
    nom = models.CharField(
        _('Nom'),
        max_length=100,
        help_text=_('Nom de la societe de transport')
    )
    adresse = models.TextField(
        _('Adresse'),
        blank=True,
        null=True,
        help_text=_('Adresse complete du transporteur')
    )
    telephone = models.CharField(
        _('Telephone'),
        max_length=20,
        blank=True,
        null=True,
        help_text=_('Numero de telephone du transporteur')
    )
    email = models.EmailField(
        _('Email'),
        blank=True,
        help_text=_('Adresse email du transporteur')
    )
    zone = models.CharField(
        _('Zone'),
        max_length=50,
        blank=True,
        null=True,
        help_text=_('Zone de couverture du transporteur')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('actif', _('Actif')),
            ('inactif', _('Inactif')),
        ],
        default='actif',
        help_text=_('Statut du transporteur')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce transporteur')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce transporteur est utilisé')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Transporteur')
        verbose_name_plural = _('Transporteurs')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']),
            models.Index(fields=['zone']),
            models.Index(fields=['statut']),
        ]

    def __str__(self):
        return f"{self.nom} - {self.zone}"


class Fiche(models.Model):
    """Modele pour les fiches de transfert."""
    numero = models.CharField(
        _('Numero'),
        max_length=50,
        unique=True,
        help_text=_('Numero de la fiche de transfert')
    )
    fichier = models.FileField(
        _('Fichier'),
        upload_to='fiches/',
        blank=True,
        null=True,
        help_text=_('Fichier PDF, JPG ou PNG de la fiche')
    )
    type_fichier = models.CharField(
        _('Type de fichier'),
        max_length=10,
        choices=[
            ('pdf', 'PDF'),
            ('jpg', 'JPG'),
            ('jpeg', 'JPEG'),
            ('png', 'PNG'),
        ],
        blank=True,
        null=True,
        help_text=_('Type de fichier de la fiche')
    )
    taille = models.IntegerField(
        _('Taille'),
        null=True,
        blank=True,
        help_text=_('Taille du fichier en octets')
    )
    description = models.TextField(
        _('Description'),
        blank=True,
        help_text=_('Description de la fiche')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de cette fiche')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site associé à cette fiche')
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Fiche')
        verbose_name_plural = _('Fiches')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['numero']),
            models.Index(fields=['type_fichier']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"Fiche {self.numero} - {self.get_type_fichier_display()}"

    def get_taille_mb(self):
        """Obtenir la taille en MB."""
        return round(self.taille / (1024 * 1024), 2)


class StatutCampagne(models.TextChoices):
    """Cycle de vie d'une campagne agricole."""
    BROUILLON = 'BROUILLON', _('Brouillon')
    PLANIFIEE = 'PLANIFIEE', _('Planifiée')
    OUVERTE = 'OUVERTE', _('Ouverte')
    SUSPENDUE = 'SUSPENDUE', _('Suspendue')
    CLOTUREE = 'CLOTUREE', _('Clôturée')
    ARCHIVEE = 'ARCHIVEE', _('Archivée')


class TypeEvenementCampagne(models.TextChoices):
    """Événements du journal de campagne."""
    CREATION = 'CREATION', _('Création')
    MODIFICATION = 'MODIFICATION', _('Modification')
    PLANIFICATION = 'PLANIFICATION', _('Planification')
    OUVERTURE = 'OUVERTURE', _('Ouverture')
    SUSPENSION = 'SUSPENSION', _('Suspension')
    REOUVERTURE = 'REOUVERTURE', _('Réouverture')
    CLOTURE = 'CLOTURE', _('Clôture')
    ARCHIVAGE = 'ARCHIVAGE', _('Archivage')
    NOTE = 'NOTE', _('Note')
    OBJECTIF = 'OBJECTIF', _('Mise à jour objectifs')


class Campagne(models.Model):
    """
    Campagne agricole : cadre temporel et opérationnel des pesées / stocks.
    Une seule campagne OUVERTE (ou SUSPENDUE) par tenant à la fois.
    """
    code = models.CharField(
        _('Code'),
        max_length=40,
        help_text=_('Code unique par organisation (ex: CAMP-2025-2026)')
    )
    nom = models.CharField(_('Nom'), max_length=150)
    description = models.TextField(_('Description'), blank=True, null=True)
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=StatutCampagne.choices,
        default=StatutCampagne.BROUILLON,
        db_index=True,
    )
    date_debut_prevue = models.DateField(_('Date début prévue'))
    date_fin_prevue = models.DateField(_('Date fin prévue'))
    date_ouverture_reelle = models.DateTimeField(
        _('Ouverture réelle'), null=True, blank=True
    )
    date_cloture_reelle = models.DateTimeField(
        _('Clôture réelle'), null=True, blank=True
    )
    tonnage_objectif_kg = models.DecimalField(
        _('Tonnage objectif (kg)'),
        max_digits=14,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
    )
    produits = models.ManyToManyField(
        'Produit',
        blank=True,
        related_name='campagnes',
        verbose_name=_('Produits concernés'),
    )
    motif_cloture = models.TextField(_('Motif de clôture'), blank=True, null=True)
    notes = models.TextField(_('Notes internes'), blank=True, null=True)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='campagnes',
        verbose_name=_('Tenant'),
    )
    # Périmètre sites : soit tous les sites du tenant, soit une sélection explicite
    tous_les_sites = models.BooleanField(
        _('Tous les sites du tenant'),
        default=False,
        help_text=_('Si coché, la campagne couvre tous les sites de l\'organisation'),
    )
    sites = models.ManyToManyField(
        'sitesmgmt.Site',
        blank=True,
        related_name='campagnes',
        verbose_name=_('Sites couverts'),
        help_text=_('Sites du tenant concernés (ignoré si « tous les sites »)'),
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='campagnes_creees',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Campagne')
        verbose_name_plural = _('Campagnes')
        ordering = ['-date_debut_prevue', '-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['tenant', 'code'],
                name='uniq_campagne_code_per_tenant',
            ),
        ]
        indexes = [
            models.Index(fields=['tenant', 'statut']),
            models.Index(fields=['date_debut_prevue', 'date_fin_prevue']),
        ]

    def __str__(self):
        return f'{self.code} — {self.nom} ({self.get_statut_display()})'

    @property
    def est_active(self):
        return self.statut in (StatutCampagne.OUVERTE, StatutCampagne.SUSPENDUE)

    @property
    def accepte_operations(self):
        """Les nouvelles opérations métier ne sont possibles que si ouverte."""
        return self.statut == StatutCampagne.OUVERTE

    def get_site_ids_couverts(self):
        """IDs des sites couverts par cette campagne."""
        if self.tous_les_sites and self.tenant_id:
            from sitesmgmt.models import Site
            return list(
                Site.objects.filter(tenant_id=self.tenant_id).values_list('id', flat=True)
            )
        return list(self.sites.values_list('id', flat=True))

    def couvre_site(self, site) -> bool:
        """True si la campagne s'applique au site donné."""
        if site is None:
            return self.tous_les_sites
        if self.tenant_id and getattr(site, 'tenant_id', None) not in (None, self.tenant_id):
            return False
        if self.tous_les_sites:
            return True
        return self.sites.filter(pk=site.pk).exists()

    def perimetre_label(self) -> str:
        if self.tous_les_sites:
            return 'Tous les sites'
        noms = list(self.sites.values_list('name', flat=True)[:5])
        if not noms:
            return 'Aucun site'
        extra = self.sites.count() - len(noms)
        label = ', '.join(noms)
        if extra > 0:
            label = f'{label} (+{extra})'
        return label

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.date_fin_prevue and self.date_debut_prevue:
            if self.date_fin_prevue < self.date_debut_prevue:
                raise ValidationError({'date_fin_prevue': _('La fin doit être postérieure au début.')})


class CampagneEvenement(models.Model):
    """Journal d'audit / étapes associées à une campagne."""
    campagne = models.ForeignKey(
        Campagne,
        on_delete=models.CASCADE,
        related_name='evenements',
    )
    type_evenement = models.CharField(
        max_length=20,
        choices=TypeEvenementCampagne.choices,
    )
    message = models.TextField()
    metadata = models.JSONField(default=dict, blank=True)
    auteur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='campagne_evenements',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = _('Événement de campagne')
        verbose_name_plural = _('Événements de campagne')
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.campagne.code} · {self.get_type_evenement_display()}'


class PeseeSequence(models.Model):
    """
    Compteurs de numérotation des pesées.
    - GENERAL : incrémente pour toutes les pesées (période = GLOBAL)
    - YEARLY  : reset chaque année (période = YYYY)
    - MONTHLY : reset chaque mois (période = YYYY-MM)
    - DAILY   : reset chaque jour (période = YYYY-MM-DD)
    """
    class SequenceType(models.TextChoices):
        GENERAL = 'GENERAL', _('Générale')
        YEARLY = 'YEARLY', _('Annuelle')
        MONTHLY = 'MONTHLY', _('Mensuelle')
        DAILY = 'DAILY', _('Journalière')

    sequence_type = models.CharField(
        _('Type de séquence'),
        max_length=20,
        choices=SequenceType.choices,
    )
    period_key = models.CharField(
        _('Clé de période'),
        max_length=20,
        help_text=_('GLOBAL, YYYY, YYYY-MM ou YYYY-MM-DD'),
    )
    last_value = models.PositiveIntegerField(
        _('Dernière valeur'),
        default=0,
    )
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Séquence de pesée')
        verbose_name_plural = _('Séquences de pesée')
        unique_together = [['sequence_type', 'period_key']]
        indexes = [
            models.Index(fields=['sequence_type', 'period_key']),
        ]

    def __str__(self):
        return f"{self.sequence_type}:{self.period_key} = {self.last_value}"

    @classmethod
    def allocate_all(cls, when=None):
        """
        Alloue de façon atomique les 4 numéros de séquence pour une nouvelle pesée.
        Retourne un dict: sequence_generale, sequence_annuelle, sequence_mensuelle, sequence_journaliere.
        """
        from django.db import transaction
        from django.utils import timezone as dj_timezone

        now = when or dj_timezone.localtime(dj_timezone.now())
        periods = {
            cls.SequenceType.GENERAL: 'GLOBAL',
            cls.SequenceType.YEARLY: now.strftime('%Y'),
            cls.SequenceType.MONTHLY: now.strftime('%Y-%m'),
            cls.SequenceType.DAILY: now.strftime('%Y-%m-%d'),
        }
        field_map = {
            cls.SequenceType.GENERAL: 'sequence_generale',
            cls.SequenceType.YEARLY: 'sequence_annuelle',
            cls.SequenceType.MONTHLY: 'sequence_mensuelle',
            cls.SequenceType.DAILY: 'sequence_journaliere',
        }

        result = {}
        with transaction.atomic():
            for seq_type, period_key in periods.items():
                seq, _created = cls.objects.select_for_update().get_or_create(
                    sequence_type=seq_type,
                    period_key=period_key,
                    defaults={'last_value': 0},
                )
                seq.last_value += 1
                seq.save(update_fields=['last_value', 'updated_at'])
                result[field_map[seq_type]] = seq.last_value
        return result


class Pesee(models.Model):
    """Modele principal pour les pesees."""
    id = models.AutoField(primary_key=True)
    reference = models.CharField(
        _('Reference'),
        max_length=40,
        unique=True,
        validators=[validate_reference],
        help_text=_('Reference unique de la pesee (PES-AAMMJJ-HHMM-RR-seq)')
    )
    sequence_generale = models.PositiveIntegerField(
        _('Séquence générale'),
        null=True,
        blank=True,
        db_index=True,
        help_text=_('Numéro incrémental global de la pesée')
    )
    sequence_annuelle = models.PositiveIntegerField(
        _('Séquence annuelle'),
        null=True,
        blank=True,
        help_text=_('Numéro incrémental dans l\'année (YYYY)')
    )
    sequence_mensuelle = models.PositiveIntegerField(
        _('Séquence mensuelle'),
        null=True,
        blank=True,
        help_text=_('Numéro incrémental dans le mois (YYYY-MM)')
    )
    sequence_journaliere = models.PositiveIntegerField(
        _('Séquence journalière'),
        null=True,
        blank=True,
        help_text=_('Numéro incrémental dans la journée (YYYY-MM-DD)')
    )
    date_heure = models.DateTimeField(
        _('Date et heure'),
        auto_now_add=True,
        help_text=_('Date et heure de la pesee')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=StatutPesee.choices,
        default=StatutPesee.EN_COURS,
        help_text=_('Statut de la pesee')
    )
    poids_brut = models.DecimalField(
        _('Poids brut'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids brut en kg')
    )
    poids_tare = models.DecimalField(
        _('Poids tare'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids tare en kg')
    )
    poids_net = models.DecimalField(
        _('Poids net'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Poids net calcule en kg')
    )
    heure_entree = models.TimeField(
        _('Heure d\'entree'),
        null=True,
        blank=True,
        help_text=_('Heure d\'entree du camion')
    )
    heure_sortie = models.TimeField(
        _('Heure de sortie'),
        null=True,
        blank=True,
        help_text=_('Heure de sortie du camion')
    )
    date_heure_premiere_pesee = models.DateTimeField(
        _('Date/heure 1ère pesée'),
        null=True,
        blank=True,
        help_text=_('Horodatage de la première pesée (chronologique)')
    )
    date_heure_deuxieme_pesee = models.DateTimeField(
        _('Date/heure 2ème pesée'),
        null=True,
        blank=True,
        help_text=_('Horodatage de la deuxième pesée (chronologique)')
    )
    
    # Relations avec les utilisateurs
    agent_premiere_pesee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees_premiere',
        verbose_name=_('Agent premiere pesee'),
        help_text=_('Utilisateur qui a effectue la premiere pesee (brut)')
    )
    
    agent_deuxieme_pesee = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees_deuxieme',
        verbose_name=_('Agent deuxieme pesee'),
        help_text=_('Utilisateur qui a effectue la deuxieme pesee (tare)')
    )
    
    agent_analyse_qualite = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees_analyse_qualite',
        verbose_name=_('Agent analyse qualite'),
        help_text=_('Utilisateur qui a effectue l\'analyse qualite')
    )
    
    observations = models.TextField(
        _('Observations'),
        blank=True,
        help_text=_('Observations de la premiere pesee')
    )
    observations_finales = models.TextField(
        _('Observations finales'),
        blank=True,
        help_text=_('Observations de la deuxieme pesee')
    )
    duree_totale = models.DurationField(
        _('Duree totale'),
        null=True,
        blank=True,
        help_text=_('Duree totale de la pesee')
    )
    
    # Nouveaux champs pour les informations complementaires
    type_pesee = models.CharField(
        _('Type de pesee'),
        max_length=20,
        choices=[
            ('reception', _('Reception')),
            ('expedition', _('Expedition')),
            ('transfert', _('Transfert')),
        ],
        default='reception',
        help_text=_('Type de pesee effectuee')
    )
    provenance = models.CharField(
        _('Provenance'),
        max_length=200,
        blank=True,
        help_text=_('Lieu de provenance')
    )
    connaissement = models.CharField(
        _('Connaissement'),
        max_length=100,
        blank=True,
        help_text=_('Numero de connaissement')
    )
    destination = models.CharField(
        _('Destination'),
        max_length=200,
        blank=True,
        help_text=_('Lieu de destination')
    )
    magasin = models.ForeignKey(
        'Magasin',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='magasin_pesees',
        verbose_name=_('Magasin'),
        help_text=_('Magasin de destination')
    )
    numero_lot = models.CharField(
        _('Numero de lot'),
        max_length=50,
        blank=True,
        help_text=_('Numero de lot du produit (legacy texte libre)')
    )
    lot = models.ForeignKey(
        'Lot',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees',
        verbose_name=_('Lot'),
        help_text=_('Lot de traçabilité rattaché'),
    )
    numero_transfert = models.CharField(
        _('Numero de transfert'),
        max_length=50,
        blank=True,
        help_text=_('Numero de transfert')
    )
    sticker = models.CharField(
        _('Sticker'),
        max_length=50,
        blank=True,
        help_text=_('Numero de sticker')
    )
    
    # Champs pour l'analyse qualite
    nb_sacs_declares = models.IntegerField(
        _('Nombre de sacs déclarés'),
        default=0,
        help_text=_('Nombre de sacs déclarés')
    )
    nb_sacs_sains = models.IntegerField(
        _('Nombre de sacs sains'),
        default=0,
        help_text=_('Nombre de sacs sains')
    )
    nb_sacs_recond = models.IntegerField(
        _('Nombre de sacs reconditionnés'),
        default=0,
        help_text=_('Nombre de sacs reconditionnés')
    )
    nb_sacs_humides = models.IntegerField(
        _('Nombre de sacs humides'),
        default=0,
        help_text=_('Nombre de sacs humides')
    )
    nb_sacs_dechires = models.IntegerField(
        _('Nombre de sacs déchirés'),
        default=0,
        help_text=_('Nombre de sacs déchirés')
    )
    nb_sacs_rejetes = models.IntegerField(
        _('Nombre de sacs rejetés'),
        default=0,
        help_text=_('Nombre de sacs rejetés')
    )
    nb_sacs_acceptes = models.IntegerField(
        _('Nombre de sacs acceptés'),
        default=0,
        help_text=_('Nombre de sacs acceptés')
    )
    poids_declares = models.DecimalField(
        _('Poids déclarés'),
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Poids déclaré en kg')
    )
    poids_acceptes = models.DecimalField(
        _('Poids acceptés'),
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text=_('Poids accepté en kg')
    )
    
    # Champs pour la mise en stock
    en_stock = models.BooleanField(
        _('En stock'),
        default=False,
        help_text=_('Indique si la pesée a été mise en stock')
    )
    date_mise_en_stock = models.DateTimeField(
        _('Date de mise en stock'),
        null=True,
        blank=True,
        help_text=_('Date et heure de la mise en stock')
    )
    note_mise_en_stock = models.TextField(
        _('Note de mise en stock'),
        blank=True,
        help_text=_('Note ou observation lors de la mise en stock')
    )
    gestionnaire_stock = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees_mises_en_stock',
        verbose_name=_('Gestionnaire de stock'),
        help_text=_('Utilisateur qui a effectué la mise en stock')
    )
    
    # Relations existantes
    camion = models.ForeignKey(
        Camion,
        on_delete=models.CASCADE,
        related_name='camion_pesees',
        verbose_name=_('Camion'),
        help_text=_('Camion concerné par la pesee')
    )
    chauffeur = models.ForeignKey(
        Chauffeur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='chauffeur_pesees',
        verbose_name=_('Chauffeur'),
        help_text=_('Chauffeur qui effectue la livraison')
    )
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name='produit_pesees',
        verbose_name=_('Produit'),
        help_text=_('Produit pesé')
    )
    conditionnement = models.ForeignKey(
        'Conditionnement',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='conditionnement_pesees',
        verbose_name=_('Conditionnement'),
        help_text=_('Type de conditionnement utilisé')
    )
    fournisseur = models.ForeignKey(
        Fournisseur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='fournisseur_pesees',
        verbose_name=_('Fournisseur'),
        help_text=_('Fournisseur du produit')
    )
    agent = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='pesees_réalisées',
        verbose_name=_('Agent'),
        help_text=_('Agent qui réalise la pesee')
    )
    pont_bascule = models.ForeignKey(
        'pont_bascule.PontBascule',
        on_delete=models.CASCADE,
        related_name='pont_bascule_pesees',
        verbose_name=_('Pont bascule'),
        help_text=_('Pont bascule utilisé')
    )
    
    # Nouvelles relations
    remorque = models.ForeignKey(
        Remorque,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='remorque_pesees',
        verbose_name=_('Remorque'),
        help_text=_('Remorque utilisée')
    )
    transporteur = models.ForeignKey(
        Transporteur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='transporteur_pesees',
        verbose_name=_('Transporteur'),
        help_text=_('Transporteur effectuant le transport')
    )
    client = models.ForeignKey(
        Client,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='client_pesees',
        verbose_name=_('Client'),
        help_text=_('Client destinataire')
    )
    exportateur = models.ForeignKey(
        Exportateur,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='exportateur_pesees',
        verbose_name=_('Exportateur'),
        help_text=_('Exportateur concerné')
    )
    convoyeur = models.ForeignKey(
        'Convoyeur',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='convoyeur_pesees',
        verbose_name=_('Convoyeur'),
        help_text=_('Convoyeur accompagnant le produit (optionnel)')
    )
    fiche = models.ForeignKey(
        Fiche,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='fiche_pesees',
        verbose_name=_('Fiche'),
        help_text=_('Fiche de transfert associée')
    )
    campagne = models.ForeignKey(
        'Campagne',
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='pesees',
        verbose_name=_('Campagne'),
        help_text=_('Campagne agricole associée à cette pesée'),
    )
    
    # Champs multi-tenant
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de cette pesée')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où cette pesée a été effectuée')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Champ pour le processus de pesée
    processus = models.CharField(
        _('Processus de pesée'),
        max_length=20,
        choices=[
            ('standard', _('Standard')),
            ('inverted', _('Inversé')),
        ],
        default='standard',
        help_text=_('Processus de pesée utilisé (standard ou inversé)')
    )

    class Meta:
        verbose_name = _('Pesee')
        verbose_name_plural = _('Pesees')
        db_table = 'weighing_pesée'  # Nom de table avec accent pour correspondre a la base de donnees
        ordering = ['-date_heure']
        indexes = [
            models.Index(fields=['reference']),
            models.Index(fields=['statut', 'date_heure']),
            models.Index(fields=['camion', 'date_heure']),
            models.Index(fields=['fournisseur', 'date_heure']),
            models.Index(fields=['sequence_generale']),
            models.Index(fields=['sequence_annuelle']),
            models.Index(fields=['sequence_mensuelle']),
            models.Index(fields=['sequence_journaliere']),
        ]

    def __str__(self):
        return f"Pesee {self.reference} - {self.produit.nom} ({self.get_statut_display()})"

    def _reference_with_global_sequence(self):
        """PES-AAMMJJ-HHMM-RR-{séquence} — ex. PES-260131-1549-68-4."""
        ref = (self.reference or '').strip().replace(' - ', '-').replace(' ', '')
        if not ref or self.sequence_generale is None:
            return ref
        parts = [part for part in ref.split('-') if part]
        if len(parts) >= 5:
            return '-'.join(parts)
        if len(parts) == 4:
            return f"{ref}-{int(self.sequence_generale)}"
        return ref

    def save(self, *args, **kwargs):
        creating = self.pk is None
        if creating and self.sequence_generale is None:
            sequences = PeseeSequence.allocate_all()
            for field, value in sequences.items():
                setattr(self, field, value)
        if creating and self.reference:
            self.reference = self._reference_with_global_sequence()
        super().save(*args, **kwargs)

    def calculer_poids_net(self):
        """Calculer le poids net = brut - (tare + sacs acceptés)."""
        if self.poids_brut is not None and self.poids_tare is not None:
            poids_acceptes = self.poids_acceptes or 0
            self.poids_net = self.poids_brut - (self.poids_tare + poids_acceptes)
            self.save(update_fields=['poids_net'])
        return self.poids_net

    def marquer_completee(self):
        """Marquer la pesee comme completee."""
        self.statut = StatutPesee.COMPLETEE
        if self.heure_sortie is None:
            from django.utils import timezone
            self.heure_sortie = timezone.now().time()
        update_fields = ['statut', 'heure_sortie']
        if self.date_heure_deuxieme_pesee is None:
            from django.utils import timezone
            self.date_heure_deuxieme_pesee = timezone.now()
            update_fields.append('date_heure_deuxieme_pesee')
        self.save(update_fields=update_fields)

    def apply_weighing_timestamps(self, validated_data: dict) -> dict:
        """
        Renseigner date_heure_premiere/deuxieme selon le processus.
        Ne remplace jamais un horodatage déjà enregistré.
        Si les deux poids arrivent dans la même requête, la 1ère garde
        l'heure de création / date_heure et seule la 2ème prend now.
        """
        from django.utils import timezone
        from decimal import Decimal

        def has_weight(value) -> bool:
            if value is None:
                return False
            try:
                return Decimal(str(value)) > 0
            except Exception:
                return False

        now = timezone.now()
        processus = validated_data.get('processus', self.processus) or 'standard'
        is_inverted = processus == 'inverted'

        final_brut = (
            validated_data['poids_brut']
            if 'poids_brut' in validated_data
            else self.poids_brut
        )
        final_tare = (
            validated_data['poids_tare']
            if 'poids_tare' in validated_data
            else self.poids_tare
        )

        had_brut = has_weight(self.poids_brut)
        had_tare = has_weight(self.poids_tare)
        has_brut = has_weight(final_brut)
        has_tare = has_weight(final_tare)

        premiere = validated_data.get(
            'date_heure_premiere_pesee', self.date_heure_premiere_pesee
        )
        deuxieme = validated_data.get(
            'date_heure_deuxieme_pesee', self.date_heure_deuxieme_pesee
        )
        first_fallback = self.date_heure or self.created_at or now

        if is_inverted:
            # Inversé : 1ère = tare, 2ème = brut
            if has_tare and not premiere:
                # Tare déjà présente sans horodatage → garder l'heure d'origine
                validated_data['date_heure_premiere_pesee'] = (
                    first_fallback if had_tare else now
                )
                if not self.heure_entree and 'heure_entree' not in validated_data:
                    stamp = validated_data['date_heure_premiere_pesee']
                    validated_data['heure_entree'] = stamp.time() if hasattr(stamp, 'time') else now.time()
            if has_brut and not deuxieme:
                # Ne dater la 2ème que si le brut vient d'arriver
                if not had_brut:
                    validated_data['date_heure_deuxieme_pesee'] = now
                    if not self.heure_sortie and 'heure_sortie' not in validated_data:
                        validated_data['heure_sortie'] = now.time()
        else:
            # Standard : 1ère = brut, 2ème = tare
            if has_brut and not premiere:
                validated_data['date_heure_premiere_pesee'] = (
                    first_fallback if had_brut else now
                )
                if not self.heure_entree and 'heure_entree' not in validated_data:
                    stamp = validated_data['date_heure_premiere_pesee']
                    validated_data['heure_entree'] = stamp.time() if hasattr(stamp, 'time') else now.time()
            if has_tare and not deuxieme:
                if not had_tare:
                    validated_data['date_heure_deuxieme_pesee'] = now
                    if not self.heure_sortie and 'heure_sortie' not in validated_data:
                        validated_data['heure_sortie'] = now.time()

        return validated_data

    def ajouter_observation(self, obs):
        """Ajouter une observation."""
        if self.observations:
            self.observations += f"\n{obs}"
        else:
            self.observations = obs
        self.save(update_fields=['observations'])

    def valider_poids(self):
        """Valider les poids de la pesee."""
        if self.poids_brut and self.poids_brut > 0:
            if self.poids_tare and self.poids_tare > 0:
                return self.poids_brut > self.poids_tare
            return True
        return False
    
    @property
    def vehicule(self):
        """Alias pour le champ camion pour la compatibilite avec le frontend."""
        return self.camion
    
    @vehicule.setter
    def vehicule(self, value):
        """Setter pour l'alias vehicule."""
        self.camion = value

    def obtenir_details(self):
        """Obtenir tous les details de la pesee."""
        return {
            'reference': self.reference,
            'statut': self.get_statut_display(),
            'poids_brut': self.poids_brut,
            'poids_tare': self.poids_tare,
            'poids_net': self.poids_net,
            'camion': self.camion.immatriculation,
            'chauffeur': f"{self.chauffeur.prenom} {self.chauffeur.nom}",
            'produit': self.produit.nom,
            'fournisseur': self.fournisseur.nom,
            'date_heure': self.date_heure,
            'heure_entree': self.heure_entree,
            'heure_sortie': self.heure_sortie,
        }


class Ticket(models.Model):
    """Modele pour les tickets de pesee."""
    reference = models.CharField(
        _('Reference'),
        max_length=40,
        unique=True,
        default='TICKET-001',
        validators=[validate_reference],
        help_text=_('Reference unique du ticket')
    )
    date_generation = models.DateTimeField(
        _('Date de generation'),
        default=timezone.now,
        help_text=_('Date et heure de generation du ticket')
    )
    format = models.CharField(
        _('Format'),
        max_length=20,
        default='PDF',
        help_text=_('Format du ticket')
    )
    contenu = models.TextField(
        _('Contenu'),
        help_text=_('Contenu du ticket')
    )
    chemin_fichier = models.CharField(
        _('Chemin du fichier'),
        max_length=255,
        blank=True,
        help_text=_('Chemin vers le fichier du ticket')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('GENERE', _('Genere')),
            ('IMPRIME', _('Imprime')),
            ('ENVOYE', _('Envoye par email')),
            ('ERREUR', _('Erreur')),
        ],
        default='GENERE',
        help_text=_('Statut du ticket')
    )
    
    # Relation avec la pesee
    pesee = models.OneToOneField(
        Pesee,
        on_delete=models.CASCADE,
        related_name='ticket',
        verbose_name=_('Pesee'),
        help_text=_('Pesee associee au ticket'),
        null=True,
        blank=True
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _('Ticket')
        verbose_name_plural = _('Tickets')
        ordering = ['-date_generation']
        indexes = [
            models.Index(fields=['reference']),
            models.Index(fields=['statut', 'date_generation']),
        ]

    def __str__(self):
        return f"Ticket {self.reference} - {self.pesee.reference}"

    def generer_contenu(self, pesee):
        """Generer le contenu du ticket."""
        self.contenu = f"""
        TICKET DE PESEE
        ================
        Reference: {pesee.reference}
        Date: {pesee.date_heure.strftime('%d/%m/%Y %H:%M')}
        Camion: {pesee.camion.immatriculation}
        Chauffeur: {pesee.chauffeur.prenom} {pesee.chauffeur.nom}
        Produit: {pesee.produit.nom}
        Fournisseur: {pesee.fournisseur.nom}
        Poids brut: {pesee.poids_brut} kg
        Statut: {pesee.get_statut_display()}
        """
        self.save(update_fields=['contenu'])
        return self.contenu

    def sauvegarder_pdf(self):
        """Sauvegarder le ticket en PDF."""
        # Implementation de la sauvegarde PDF
        return True

    def imprimer(self):
        """Imprimer le ticket."""
        # Implementation de l'impression
        self.statut = 'IMPRIMÉ'
        self.save(update_fields=['statut'])
        return True

    def envoyer_email(self):
        """Envoyer le ticket par email."""
        # Implementation de l'envoi par email
        self.statut = 'ENVOYÉ'
        self.save(update_fields=['statut'])
        return True


# Garder l'ancien modele WeighingTicket pour la compatibilite
class WeighingTicket(models.Model):
    """
    Model for weighing tickets.
    """
    STATUS_CHOICES = [
        ('EN_ATTENTE_TARE', _('En attente de tare')),
        ('COMPLET', _('Complet')),
        ('REFOULE', _('Refoule')),
        ('ANNULE', _('Annule')),
    ]
    
    reference = models.CharField(
        _('Reference'),
        max_length=20,
        unique=True,
        validators=[validate_reference],
        help_text=_('Reference unique du ticket')
    )
    
    status = models.CharField(
        _('Statut'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='EN_ATTENTE_TARE',
        help_text=_('Statut du ticket de pesee')
    )
    
    product = models.CharField(
        _('Produit'),
        max_length=100,
        help_text=_('Nom du produit pese')
    )
    
    cooperative = models.CharField(
        _('Cooperative'),
        max_length=100,
        default='N/A',
        validators=[validate_cooperative_name],
        help_text=_('Nom de la cooperative')
    )
    
    driver_name = models.CharField(
        _('Nom du chauffeur'),
        max_length=100,
        help_text=_('Nom complet du chauffeur')
    )
    
    truck_plate = models.CharField(
        _('Plaque du camion'),
        max_length=20,
        validators=[validate_plate_number],
        help_text=_('Numero de plaque du camion')
    )
    
    lot_number = models.CharField(
        _('Numero de lot'),
        max_length=50,
        blank=True,
        help_text=_('Numero de lot du produit')
    )
    
    brut_weight = models.DecimalField(
        _('Poids brut'),
        max_digits=8,
        decimal_places=2,
        validators=[validate_weight],
        help_text=_('Poids brut en kg')
    )
    
    tare_weight = models.DecimalField(
        _('Poids tare'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids tare en kg')
    )
    
    net_weight = models.DecimalField(
        _('Poids net'),
        max_digits=8,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Poids net calcule en kg')
    )
    
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        related_name='weighing_tickets',
        verbose_name=_('Site'),
        help_text=_('Site ou la pesee a ete effectuee')
    )
    
    created_by = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='weighing_tickets_created',
        verbose_name=_('Cree par'),
        help_text=_('Utilisateur qui a cree le ticket')
    )
    
    created_at = models.DateTimeField(
        _('Cree le'),
        auto_now_add=True
    )
    
    updated_at = models.DateTimeField(
        _('Mis a jour le'),
        auto_now=True
    )
    
    notes = models.TextField(
        _('Notes'),
        blank=True,
        help_text=_('Notes additionnelles')
    )
    
    class Meta:
        verbose_name = _('Ticket de pesee')
        verbose_name_plural = _('Tickets de pesee')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['truck_plate', 'created_at']),
            models.Index(fields=['status', 'created_at']),
            models.Index(fields=['site', 'created_at']),
        ]
        
    def __str__(self):
        return f"Ticket {self.reference} - {self.product} ({self.status})"
    
    def save(self, *args, **kwargs):
        """
        Calculate net weight if both brut and tare are available.
        """
        if self.brut_weight and self.tare_weight:
            self.net_weight = self.brut_weight - self.tare_weight
        super().save(*args, **kwargs)
    
    @property
    def is_complete(self):
        """
        Check if ticket is complete.
        """
        return self.status == 'COMPLET'
    
    @property
    def can_edit(self):
        """
        Check if ticket can be edited.
        """
        return self.status in ['EN_ATTENTE_TARE']
    
    def get_status_display_fr(self):
        """
        Get French status display.
        """
        status_map = {
            'EN_ATTENTE_TARE': 'En attente de tare',
            'COMPLET': 'Complet',
            'REFOULE': 'Refoule',
            'ANNULE': 'Annule',
        }
        return status_map.get(self.status, self.status)


class WeighingWorkflow(models.Model):
    """Modele pour gerer le workflow de pesee multi-etapes."""
    WORKFLOW_STATUS_CHOICES = [
        ('DRAFT', _('Brouillon')),
        ('GROSS_WEIGHT_SAVED', _('Poids brut enregistre')),
        ('QUALITY_ANALYSIS_SAVED', _('Analyse qualite enregistree')),
        ('TARE_WEIGHT_SAVED', _('Poids tare enregistre')),
        ('COMPLETED', _('Termine')),
        ('ARCHIVED', _('Archive')),
        ('CANCELLED', _('Annule')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(
        _('Code de pesee'),
        max_length=20,
        unique=True,
        help_text=_('Code unique de la pesee')
    )
    tenant_id = models.UUIDField(
        _('ID du tenant'),
        null=True,
        blank=True,
        help_text=_('Identifiant du tenant')
    )
    site_id = models.UUIDField(
        _('ID du site'),
        null=True,
        blank=True,
        help_text=_('Identifiant du site')
    )
    
    # Informations generales
    type_pesee = models.CharField(
        _('Type de pesee'),
        max_length=20,
        choices=[
            ('reception', _('Reception')),
            ('expedition', _('Expedition')),
            ('transfert', _('Transfert')),
        ],
        default='reception',
        help_text=_('Type de pesee effectuee')
    )
    
    # Vehicule et transport
    vehicule = models.CharField(
        _('Vehicule'),
        max_length=100,
        blank=True,
        help_text=_('Immatriculation du vehicule')
    )
    remorque = models.CharField(
        _('Remorque'),
        max_length=100,
        blank=True,
        help_text=_('Immatriculation de la remorque')
    )
    transporteur = models.CharField(
        _('Transporteur'),
        max_length=100,
        blank=True,
        help_text=_('Nom du transporteur')
    )
    chauffeur = models.CharField(
        _('Chauffeur'),
        max_length=100,
        blank=True,
        help_text=_('Nom du chauffeur')
    )
    
    # Origine et destination
    provenance = models.CharField(
        _('Provenance'),
        max_length=200,
        blank=True,
        help_text=_('Lieu de provenance')
    )
    connaissement = models.CharField(
        _('Connaissement'),
        max_length=100,
        blank=True,
        help_text=_('Numero de connaissement')
    )
    destination = models.CharField(
        _('Destination'),
        max_length=200,
        blank=True,
        help_text=_('Lieu de destination')
    )
    magasin = models.CharField(
        _('Magasin'),
        max_length=100,
        blank=True,
        help_text=_('Magasin de destination')
    )
    numero_lot = models.CharField(
        _('Numero de lot'),
        max_length=50,
        blank=True,
        help_text=_('Numero de lot du produit')
    )
    
    # Client/Fournisseur/Exportateur
    client = models.CharField(
        _('Client'),
        max_length=100,
        blank=True,
        help_text=_('Nom du client')
    )
    fournisseur = models.CharField(
        _('Fournisseur'),
        max_length=100,
        blank=True,
        help_text=_('Nom du fournisseur')
    )
    exportateur = models.CharField(
        _('Exportateur'),
        max_length=100,
        blank=True,
        help_text=_('Nom de l\'exportateur')
    )
    numero_transfert = models.CharField(
        _('Numéro de transfert'),
        max_length=50,
        blank=True,
        help_text=_('Numéro de transfert')
    )
    sticker = models.CharField(
        _('Sticker'),
        max_length=50,
        blank=True,
        help_text=_('Numéro de sticker')
    )
    
    # Produit
    produit = models.CharField(
        _('Produit'),
        max_length=100,
        blank=True,
        help_text=_('Nom du produit')
    )
    
    # Poids
    gross_weight = models.DecimalField(
        _('Poids brut'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids brut en kg')
    )
    tare_weight = models.DecimalField(
        _('Poids tare'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[validate_weight],
        help_text=_('Poids tare en kg')
    )
    net_weight = models.DecimalField(
        _('Poids net'),
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Poids net calculé en kg')
    )
    
    # Workflow
    current_step = models.IntegerField(
        _('Étape actuelle'),
        default=1,
        validators=[MinValueValidator(1), MaxValueValidator(4)],
        help_text=_('Étape actuelle du workflow (1-4)')
    )
    workflow_status = models.CharField(
        _('Statut du workflow'),
        max_length=30,
        choices=WORKFLOW_STATUS_CHOICES,
        default='DRAFT',
        help_text=_('Statut actuel du workflow')
    )
    
    # Observations
    observations = models.TextField(
        _('Observations'),
        blank=True,
        help_text=_('Observations générales')
    )
    
    # Timestamps et audit
    gross_weight_at = models.DateTimeField(
        _('Poids brut enregistré le'),
        null=True,
        blank=True,
        help_text=_('Date et heure d\'enregistrement du poids brut')
    )
    gross_weight_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='gross_weight_weighings',
        verbose_name=_('Utilisateur poids brut'),
        help_text=_('Utilisateur qui a enregistre le poids brut')
    )
    
    quality_analysis_at = models.DateTimeField(
        _('Analyse qualite enregistree le'),
        null=True,
        blank=True,
        help_text=_('Date et heure d\'enregistrement de l\'analyse qualite')
    )
    quality_analysis_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='quality_analysis_weighings',
        verbose_name=_('Utilisateur analyse qualite'),
        help_text=_('Utilisateur qui a enregistre l\'analyse qualité')
    )
    
    tare_weight_at = models.DateTimeField(
        _('Poids tare enregistré le'),
        null=True,
        blank=True,
        help_text=_('Date et heure d\'enregistrement du poids tare')
    )
    tare_weight_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tare_weight_weighings',
        verbose_name=_('Utilisateur poids tare'),
        help_text=_('Utilisateur qui a enregistre le poids tare')
    )
    
    archived_at = models.DateTimeField(
        _('Archive le'),
        null=True,
        blank=True,
        help_text=_('Date et heure d\'archivage')
    )
    archived_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='archived_weighings',
        verbose_name=_('Archivé par'),
        help_text=_('Utilisateur qui a archivé la pesee')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Workflow de pesee')
        verbose_name_plural = _('Workflows de pesee')
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['code']),
            models.Index(fields=['workflow_status', 'created_at']),
            models.Index(fields=['tenant_id', 'site_id']),
            models.Index(fields=['vehicule', 'created_at']),
        ]
    
    def __str__(self):
        return f"Workflow {self.code} - {self.workflow_status}"
    
    def save(self, *args, **kwargs):
        """Calculer automatiquement le poids net si brut et tare sont disponibles."""
        if self.gross_weight and self.tare_weight:
            self.net_weight = self.gross_weight - self.tare_weight
        super().save(*args, **kwargs)
    
    def can_proceed_to_step(self, step):
        """Verifier si on peut passer a l'etape specifiee."""
        if step == 1:
            return True
        elif step == 2:
            return self.gross_weight is not None
        elif step == 3:
            return self.gross_weight is not None and self.workflow_status in ['GROSS_WEIGHT_SAVED', 'QUALITY_ANALYSIS_SAVED']
        elif step == 4:
            return self.gross_weight is not None and self.tare_weight is not None
        return False
    
    def get_step_status(self, step):
        """Obtenir le statut d'une etape specifique."""
        if step == 1:
            return 'completed' if self.gross_weight else 'pending'
        elif step == 2:
            return 'completed' if self.workflow_status in ['QUALITY_ANALYSIS_SAVED', 'TARE_WEIGHT_SAVED', 'COMPLETED', 'ARCHIVED'] else 'pending'
        elif step == 3:
            return 'completed' if self.tare_weight else 'pending'
        elif step == 4:
            return 'completed' if self.workflow_status in ['COMPLETED', 'ARCHIVED'] else 'pending'
        return 'pending'


class WeighingAnalysis(models.Model):
    """Modele pour l'analyse qualite des pesees."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.OneToOneField(
        WeighingWorkflow,
        on_delete=models.CASCADE,
        related_name='quality_analysis',
        verbose_name=_('Workflow'),
        help_text=_('Workflow de pesee associe')
    )
    
    # Analyse des sacs
    nb_sacs_declares = models.IntegerField(
        _('Nombre de sacs declares'),
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Nombre de sacs declares')
    )
    nb_sacs_sains = models.IntegerField(
        _('Nombre de sacs sains'),
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Nombre de sacs sains')
    )
    nb_sacs_recond = models.IntegerField(
        _('Nombre de sacs reconditionnes'),
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Nombre de sacs reconditionnes')
    )
    nb_sacs_humides = models.IntegerField(
        _('Nombre de sacs humides'),
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Nombre de sacs humides')
    )
    nb_sacs_dechires = models.IntegerField(
        _('Nombre de sacs dechires'),
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Nombre de sacs dechires')
    )
    
    # Observations
    observations = models.TextField(
        _('Observations'),
        blank=True,
        help_text=_('Observations sur la qualite')
    )
    
    # Parametres qualite (JSON)
    quality_parameters = models.JSONField(
        _('Parametres qualite'),
        default=dict,
        blank=True,
        help_text=_('Parametres de qualite au format JSON')
    )
    
    # Resultats
    quality_score = models.DecimalField(
        _('Score qualite'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
        help_text=_('Score de qualite (0-100)')
    )
    quality_status = models.CharField(
        _('Statut qualite'),
        max_length=20,
        choices=[
            ('EXCELLENT', _('Excellent')),
            ('BON', _('Bon')),
            ('MOYEN', _('Moyen')),
            ('MAUVAIS', _('Mauvais')),
            ('REJETE', _('Rejete')),
        ],
        null=True,
        blank=True,
        help_text=_('Statut de la qualite')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Analyse qualite')
        verbose_name_plural = _('Analyses qualite')
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Analyse qualite - {self.workflow.code}"
    
    def calculate_quality_score(self):
        """Calculer le score de qualite base sur les sacs."""
        if self.nb_sacs_declares == 0:
            return 0
        
        total_sacs = self.nb_sacs_declares
        sacs_acceptables = self.nb_sacs_sains + self.nb_sacs_recond
        
        if total_sacs > 0:
            score = (sacs_acceptables / total_sacs) * 100
            self.quality_score = round(score, 2)
            self.save(update_fields=['quality_score'])
        
        return self.quality_score
    
    def determine_quality_status(self):
        """Determiner le statut de qualite base sur le score."""
        if not self.quality_score:
            self.calculate_quality_score()
        
        if self.quality_score >= 90:
            self.quality_status = 'EXCELLENT'
        elif self.quality_score >= 75:
            self.quality_status = 'BON'
        elif self.quality_score >= 60:
            self.quality_status = 'MOYEN'
        elif self.quality_score >= 40:
            self.quality_status = 'MAUVAIS'
        else:
            self.quality_status = 'REJETE'
        
        self.save(update_fields=['quality_status'])
        return self.quality_status


class WeighingStep(models.Model):
    """Modele pour tracer les etapes du workflow de pesee."""
    STEP_CHOICES = [
        (1, _('Pesee brut')),
        (2, _('Analyse qualite')),
        (3, _('Pesee tare')),
        (4, _('Ticket final')),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    workflow = models.ForeignKey(
        WeighingWorkflow,
        on_delete=models.CASCADE,
        related_name='steps',
        verbose_name=_('Workflow'),
        help_text=_('Workflow de pesee associe')
    )
    step_number = models.IntegerField(
        _('Numero d\'étape'),
        choices=STEP_CHOICES,
        help_text=_('Numéro de l\'etape')
    )
    step_name = models.CharField(
        _('Nom de l\'étape'),
        max_length=100,
        help_text=_('Nom de l\'etape')
    )
    status = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('PENDING', _('En attente')),
            ('IN_PROGRESS', _('En cours')),
            ('COMPLETED', _('Terminee')),
            ('ERROR', _('Erreur')),
        ],
        default='PENDING',
        help_text=_('Statut de l\'étape')
    )
    
    # Donnees de l'etape
    step_data = models.JSONField(
        _('Donnees de l\'étape'),
        default=dict,
        blank=True,
        help_text=_('Données spécifiques à l\'etape au format JSON')
    )
    
    # Validation
    is_validated = models.BooleanField(
        _('Validee'),
        default=False,
        help_text=_('Si l\'étape a été validée')
    )
    validation_errors = models.JSONField(
        _('Erreurs de validation'),
        default=list,
        blank=True,
        help_text=_('Liste des erreurs de validation')
    )
    
    # Timestamps et audit
    started_at = models.DateTimeField(
        _('Démarrée le'),
        null=True,
        blank=True,
        help_text=_('Date et heure de démarrage de l\'etape')
    )
    completed_at = models.DateTimeField(
        _('Terminee le'),
        null=True,
        blank=True,
        help_text=_('Date et heure de fin de l\'étape')
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='weighing_steps',
        verbose_name=_('Utilisateur'),
        help_text=_('Utilisateur qui a effectué l\'etape')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Etape de pesee')
        verbose_name_plural = _('Etapes de pesee')
        ordering = ['workflow', 'step_number']
        unique_together = ['workflow', 'step_number']
        indexes = [
            models.Index(fields=['workflow', 'step_number']),
            models.Index(fields=['status', 'created_at']),
        ]
    
    def __str__(self):
        return f"Etape {self.step_number} - {self.workflow.code}"
    
    def start_step(self, user=None):
        """Demarrer l'etape."""
        self.status = 'IN_PROGRESS'
        self.started_at = timezone.now()
        self.user = user
        self.save(update_fields=['status', 'started_at', 'user'])
    
    def complete_step(self, step_data=None, user=None):
        """Terminer l'etape."""
        self.status = 'COMPLETED'
        self.completed_at = timezone.now()
        self.is_validated = True
        if step_data:
            self.step_data = step_data
        if user:
            self.user = user
        self.save(update_fields=['status', 'completed_at', 'is_validated', 'step_data', 'user'])
    
    def mark_error(self, errors, user=None):
        """Marquer l'etape comme ayant des erreurs."""
        self.status = 'ERROR'
        self.validation_errors = errors
        if user:
            self.user = user
        self.save(update_fields=['status', 'validation_errors', 'user'])


class Magasin(models.Model):
    
    """Modele pour les magasins/depots ou sont stockes les produits."""
    
    nom = models.CharField(_('Nom du magasin'), max_length=100)
    code = models.CharField(_('Code du magasin'), max_length=20, unique=True)
    type_magasin = models.CharField(_('Type'), max_length=50, choices=[
        ('DEPOT', _('Depot')), ('MAGASIN', _('Magasin')), ('ENTREPOT', _('Entrepot')),
        ('SILO', _('Silo')), ('HANGAR', _('Hangar')), ('PLATEFORME', _('Plateforme'))
    ], default='MAGASIN')
    
    adresse = models.TextField(_('Adresse'))
    ville = models.CharField(_('Ville'), max_length=100)
    region = models.CharField(_('Region'), max_length=100, blank=True)
    pays = models.CharField(_('Pays'), max_length=100, default='Cote d\'Ivoire')
    code_postal = models.CharField(_('Code postal'), max_length=10, blank=True)
    
    latitude = models.DecimalField(_('Latitude'), max_digits=10, decimal_places=7, null=True, blank=True)
    longitude = models.DecimalField(_('Longitude'), max_digits=10, decimal_places=7, null=True, blank=True)
    
    capacite_maximale = models.DecimalField(_('Capacité max (t)'), max_digits=10, decimal_places=2, null=True, blank=True)
    surface = models.DecimalField(_('Surface (m²)'), max_digits=10, decimal_places=2, null=True, blank=True)
    hauteur = models.DecimalField(_('Hauteur (m)'), max_digits=5, decimal_places=2, null=True, blank=True)
    
    equipements = models.TextField(_('Équipements'), blank=True)
    installations = models.TextField(_('Installations'), blank=True)
    
    responsable_nom = models.CharField(_('Responsable'), max_length=100, blank=True)
    responsable_telephone = models.CharField(_('Tél responsable'), max_length=20, blank=True)
    responsable_email = models.EmailField(_('Email responsable'), blank=True)
    
    statut = models.CharField(_('Statut'), max_length=20, choices=[
        ('ACTIF', _('Actif')), ('INACTIF', _('Inactif')), 
        ('MAINTENANCE', _('Maintenance')), ('FERME', _('Fermé'))
    ], default='ACTIF')
    est_operational = models.BooleanField(_('Opérationnel'), default=True)
    
    horaires_ouverture = models.TextField(_('Horaires'), blank=True)
    
    site = models.ForeignKey('sitesmgmt.Site', on_delete=models.CASCADE, verbose_name=_('Site'))
    produits_acceptes = models.ManyToManyField('Produit', blank=True, verbose_name=_('Produits acceptés'))
    
    notes = models.TextField(_('Notes'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Magasin')
        verbose_name_plural = _('Magasins')
        ordering = ['nom']
        indexes = [
            models.Index(fields=['nom']), models.Index(fields=['code']),
            models.Index(fields=['type_magasin']), models.Index(fields=['statut']),
            models.Index(fields=['site'])
        ]
    
    def __str__(self):
        return f"{self.nom} ({self.code})"


class AnalyseQualite(models.Model):
    """Modele pour l'analyse qualite d'une pesee."""
    
    pesee = models.OneToOneField(
        'Pesee',
        on_delete=models.CASCADE,
        related_name='analyse_qualite',
        verbose_name=_('Pesee'),
        help_text=_('Pesee associee a cette analyse')
    )
    
    # Nouveaux criteres de qualite
    grainnage = models.CharField(
        _('Grainnage (N/kg)'),
        max_length=50,
        null=True,
        blank=True,
        help_text=_('Nombre de grains par kilo (ex: 180/200)')
    )
    
    refraction_sacherie = models.DecimalField(
        _('Refraction Sacherie'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Mesure de refraction pour la sacherie')
    )
    
    humidite = models.DecimalField(
        _('Taux d\'humidite (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux d\'humidite en pourcentage')
    )
    
    quality = models.DecimalField(
        _('Qualite'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Qualite numerique')
    )
    
    quality_level = models.CharField(
        _('Niveau de qualite'),
        max_length=20,
        choices=[
            ('EXCELLENT', _('Excellent')),
            ('BON', _('Bon')),
            ('MOYEN', _('Moyen')),
            ('FAIBLE', _('Faible')),
            ('TRES_FAIBLE', _('Tres faible')),
        ],
        null=True,
        blank=True,
        help_text=_('Niveau de qualite')
    )
    
    # Anciens criteres de qualite (optionnels pour compatibilite)
    moisture = models.DecimalField(
        _('Humidite (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux d\'humidité en pourcentage')
    )
    
    proteins = models.DecimalField(
        _('Protéines (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux de protéines en pourcentage')
    )
    
    quality_numbers = models.CharField(
        _('Chiffres de qualité'),
        max_length=50,
        null=True,
        blank=True,
        help_text=_('Chiffres de qualité pour les qualité produit (ex: 180/200)')
    )
    
    refraction_hum = models.DecimalField(
        _('Refraction Humidite'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Refraction pour l\'humidité')
    )
    
    refraction_qlt = models.DecimalField(
        _('Réfraction Qualité'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Réfraction pour la qualité')
    )
    
    hectoliter_weight = models.DecimalField(
        _('Poids hectolitre (kg/hl)'),
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Poids par hectolitre')
    )
    
    impurities = models.DecimalField(
        _('Impuretés (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux d\'impuretes en pourcentage')
    )
    
    broken_grains = models.DecimalField(
        _('Grains casses (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux de grains casses en pourcentage')
    )
    
    germinated_grains = models.DecimalField(
        _('Grains germes (%)'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Taux de grains germes en pourcentage')
    )
    
    # Decision qualite
    QUALITY_DECISION_CHOICES = [
        ('ACCEPTE', _('Accepte')),
        ('ACCEPTE_RESERVE', _('Accepte avec reserve')),
        ('REFUSE', _('Refuse')),
    ]
    
    quality_decision = models.CharField(
        _('Decision qualite'),
        max_length=20,
        choices=QUALITY_DECISION_CHOICES,
        null=True,
        blank=True,
        help_text=_('Decision finale sur la qualite')
    )
    
    # Score de qualite calcule
    quality_score = models.DecimalField(
        _('Score qualite'),
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        help_text=_('Score de qualite calcule automatiquement')
    )
    
    # Observations
    observations = models.TextField(
        _('Observations'),
        blank=True,
        help_text=_('Observations sur la qualite du produit')
    )
    
    # Utilisateur qui a effectue l'analyse
    analysed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name=_('Analysé par'),
        help_text=_('Utilisateur qui a effectué l\'analyse')
    )
    
    # Timestamps
    analysed_at = models.DateTimeField(
        _('Analyse le'),
        auto_now_add=True,
        help_text=_('Date et heure de l\'analyse')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Analyse qualite')
        verbose_name_plural = _('Analyses qualite')
        ordering = ['-analysed_at']
        indexes = [
            models.Index(fields=['pesee']),
            models.Index(fields=['quality_decision']),
            models.Index(fields=['analysed_at']),
        ]
    
    def __str__(self):
        return f"Analyse qualite - {self.pesee.reference}"
    
    def calculate_quality_score(self):
        """Calculer le score de qualite base sur les nouveaux criteres."""
        score = 0
        criteria_count = 0
        
        # Nouveaux criteres de qualite
        # Humidite (seuil: ≤10%)
        if self.humidite is not None:
            criteria_count += 1
            if self.humidite <= 10:
                score += 100
            elif self.humidite <= 12:
                score += 80
            elif self.humidite <= 15:
                score += 60
            else:
                score += 0
        
        # Qualite (seuil: ≥45)
        if self.quality is not None:
            criteria_count += 1
            if self.quality >= 50:
                score += 100
            elif self.quality >= 45:
                score += 80
            elif self.quality >= 40:
                score += 60
            else:
                score += 0
        
        # Niveau de qualite
        if self.quality_level:
            criteria_count += 1
            if self.quality_level == 'EXCELLENT':
                score += 100
            elif self.quality_level == 'BON':
                score += 80
            elif self.quality_level == 'MOYEN':
                score += 60
            elif self.quality_level == 'FAIBLE':
                score += 40
            else:  # TRES_FAIBLE
                score += 20
        
        # Anciens criteres (pour compatibilite)
        # Humidite (seuil: ≤14%)
        if self.moisture is not None:
            criteria_count += 1
            if self.moisture <= 14:
                score += 100
            elif self.moisture <= 15:
                score += 80
            elif self.moisture <= 16:
                score += 60
            else:
                score += 0
        
        # Proteines (seuil: ≥11%)
        if self.proteins is not None:
            criteria_count += 1
            if self.proteins >= 12:
                score += 100
            elif self.proteins >= 11:
                score += 80
            elif self.proteins >= 10:
                score += 60
            else:
                score += 0
        
        # Poids hectolitre (seuil: ≥75 kg/hl)
        if self.hectoliter_weight is not None:
            criteria_count += 1
            if self.hectoliter_weight >= 78:
                score += 100
            elif self.hectoliter_weight >= 75:
                score += 80
            elif self.hectoliter_weight >= 72:
                score += 60
            else:
                score += 0
        
        # Impuretes (seuil: ≤2%)
        if self.impurities is not None:
            criteria_count += 1
            if self.impurities <= 1:
                score += 100
            elif self.impurities <= 2:
                score += 80
            elif self.impurities <= 3:
                score += 60
            else:
                score += 0
        
        # Grains casses (seuil: ≤2%)
        if self.broken_grains is not None:
            criteria_count += 1
            if self.broken_grains <= 1:
                score += 100
            elif self.broken_grains <= 2:
                score += 80
            elif self.broken_grains <= 3:
                score += 60
            else:
                score += 0
        
        # Grains germes (seuil: ≤1%)
        if self.germinated_grains is not None:
            criteria_count += 1
            if self.germinated_grains <= 0.5:
                score += 100
            elif self.germinated_grains <= 1:
                score += 80
            elif self.germinated_grains <= 2:
                score += 60
            else:
                score += 0
        
        if criteria_count > 0:
            self.quality_score = round(score / criteria_count, 2)
        else:
            self.quality_score = 0
        
        return self.quality_score
    
    def get_quality_status(self):
        """Obtenir le statut de qualite base sur le score."""
        if self.quality_score is None:
            return 'NON_ANALYSE'
        elif self.quality_score >= 80:
            return 'EXCELLENT'
        elif self.quality_score >= 60:
            return 'BON'
        elif self.quality_score >= 40:
            return 'MOYEN'
        else:
            return 'MAUVAIS'
    
    def save(self, *args, **kwargs):
        """Sauvegarder en calculant automatiquement le score."""
        self.calculate_quality_score()
        super().save(*args, **kwargs)


class Convoyeur(models.Model):
    """Modele pour les convoyeurs qui accompagnent les produits."""
    
    nom = models.CharField(_('Nom'), max_length=100)
    prenom = models.CharField(_('Prenom'), max_length=100, blank=True)
    nom_complet = models.CharField(_('Nom complet'), max_length=200, blank=True)
    
    numero_identification = models.CharField(_('N° identification'), max_length=50, unique=True, blank=True, null=True)
    type_identification = models.CharField(_('Type ID'), max_length=20, choices=[
        ('CNI', _('CNI')), ('PASSEPORT', _('Passeport')), ('PERMIS', _('Permis')),
        ('BADGE', _('Badge')), ('AUTRE', _('Autre'))
    ], default='CNI')
    
    telephone = models.CharField(_('Telephone'), max_length=20, blank=True)
    telephone_secondaire = models.CharField(_('Tel secondaire'), max_length=20, blank=True)
    email = models.EmailField(_('Email'), blank=True)
    
    adresse = models.TextField(_('Adresse'), blank=True)
    ville = models.CharField(_('Ville'), max_length=100, blank=True)
    
    entreprise = models.CharField(_('Entreprise'), max_length=200, blank=True)
    fonction = models.CharField(_('Fonction'), max_length=100, blank=True)
    numero_badge = models.CharField(_('N° badge'), max_length=50, blank=True)
    
    statut = models.CharField(_('Statut'), max_length=20, choices=[
        ('ACTIF', _('Actif')), ('INACTIF', _('Inactif')), 
        ('SUSPENDU', _('Suspendu')), ('BLOQUE', _('Bloque'))
    ], default='ACTIF')
    est_autorise = models.BooleanField(_('Autorise'), default=True)
    
    camion_attache = models.ForeignKey('Camion', on_delete=models.SET_NULL, null=True, blank=True, verbose_name=_('Camion attache'))
    
    niveau_acces = models.CharField(_('Niveau acces'), max_length=20, choices=[
        ('BASIC', _('Basique')), ('STANDARD', _('Standard')), 
        ('ELEVE', _('Eleve')), ('ADMIN', _('Admin'))
    ], default='STANDARD')
    zones_autorisees = models.TextField(_('Zones autorisees'), blank=True)
    
    certifications = models.TextField(_('Certifications'), blank=True)
    formations = models.TextField(_('Formations'), blank=True)
    date_derniere_formation = models.DateField(_('Derniere formation'), null=True, blank=True)
    
    nombre_accompagnements = models.PositiveIntegerField(_('Nbr accompagnements'), default=0)
    date_dernier_accompagnement = models.DateTimeField(_('Dernier accompagnement'), null=True, blank=True)
    
    notes = models.TextField(_('Notes'), blank=True)
    observations_securite = models.TextField(_('Obs securite'), blank=True)
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Tenant'),
        help_text=_('Tenant propriétaire de ce convoyeur')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        verbose_name=_('Site'),
        help_text=_('Site où ce convoyeur intervient')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Convoyeur')
        verbose_name_plural = _('Convoyeurs')
        ordering = ['nom', 'prenom']
        indexes = [
            models.Index(fields=['nom', 'prenom']), models.Index(fields=['numero_identification']),
            models.Index(fields=['statut']), models.Index(fields=['camion_attache']),
            models.Index(fields=['entreprise'])
        ]
    
    def __str__(self):
        return f"{self.prenom} {self.nom}"
    
    def save(self, *args, **kwargs):
        if not self.nom_complet:
            self.nom_complet = f"{self.prenom} {self.nom}".strip()
        super().save(*args, **kwargs)


class Email(models.Model):
    """Modele pour stocker l'historique des envois d'emails."""
    
    STATUT_CHOICES = [
        ('PENDING', 'En attente'),
        ('SENT', 'Envoye'),
        ('FAILED', 'Echec'),
        ('DELIVERED', 'Livre'),
        ('BOUNCED', 'Rejete'),
    ]
    
    pesee = models.ForeignKey(Pesee, on_delete=models.CASCADE, related_name='emails', verbose_name="Pesee")
    recipients = models.JSONField(verbose_name="Destinataires")
    cc = models.JSONField(default=list, blank=True, verbose_name="Copie")
    bcc = models.JSONField(default=list, blank=True, verbose_name="Copie cachee")
    subject = models.CharField(max_length=255, verbose_name="Sujet")
    message = models.TextField(verbose_name="Message")
    pdf_filename = models.CharField(max_length=255, verbose_name="Nom du fichier PDF")
    pdf_content = models.TextField(verbose_name="Contenu PDF (base64)")
    status = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PENDING', verbose_name="Statut")
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="Date d'envoi")
    error_message = models.TextField(blank=True, verbose_name="Message d'erreur")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Email"
        verbose_name_plural = "Emails"
        ordering = ['-created_at']

    def __str__(self):
        return f"Email - {self.pesee.code} - {self.subject}"

    @property
    def status_display(self):
        return dict(self.STATUT_CHOICES).get(self.status, self.status)

    @property
    def recipients_count(self):
        return len(self.recipients) if self.recipients else 0


class Refoulement(models.Model):
    """Modèle pour gérer les refoulements de pesées."""
    
    pesee = models.OneToOneField(
        Pesee, 
        on_delete=models.CASCADE, 
        related_name='refoulement',
        verbose_name="Pesée"
    )
    numero_refoulement = models.CharField(
        max_length=50, 
        unique=True, 
        verbose_name="Numéro de refoulement"
    )
    motifs = models.JSONField(
        verbose_name="Motifs de refoulement",
        help_text="Liste des motifs sélectionnés"
    )
    observations = models.TextField(
        blank=True,
        verbose_name="Observations",
        help_text="Observations détaillées du refoulement"
    )
    agent_refoulement = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='refoulements_effectues',
        verbose_name="Agent de refoulement"
    )
    date_refoulement = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Date de refoulement"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Refoulement"
        verbose_name_plural = "Refoulements"
        ordering = ['-date_refoulement']

    def __str__(self):
        return f"Refoulement {self.numero_refoulement} - {self.pesee.reference}"

    def save(self, *args, **kwargs):
        if not self.numero_refoulement:
            # Générer un numéro de refoulement unique
            import uuid
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            unique_id = str(uuid.uuid4())[:8].upper()
            self.numero_refoulement = f"REF-{timestamp}-{unique_id}"
        super().save(*args, **kwargs)

    @property
    def motifs_display(self):
        """Retourne les motifs formatés pour l'affichage."""
        if isinstance(self.motifs, list):
            # Extraire les libellés des motifs
            libelles = []
            for motif in self.motifs:
                if isinstance(motif, dict):
                    libelles.append(motif.get('libelle', motif.get('nom', str(motif))))
                else:
                    libelles.append(str(motif))
            return ', '.join(libelles)
        return str(self.motifs) if self.motifs else 'Aucun motif'


class Stock(models.Model):
    """Modèle pour gérer les stocks de produits par magasin."""
    
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name='stocks',
        verbose_name=_('Produit'),
        help_text=_('Produit stocké')
    )
    magasin = models.ForeignKey(
        Magasin,
        on_delete=models.CASCADE,
        related_name='stocks',
        verbose_name=_('Magasin'),
        help_text=_('Magasin de stockage')
    )
    
    # Quantités
    quantite_entree = models.DecimalField(
        _('Quantité entrée'),
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Quantité totale entrée en kg')
    )
    quantite_sortie = models.DecimalField(
        _('Quantité sortie'),
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Quantité totale sortie en kg')
    )
    stock_actuel = models.DecimalField(
        _('Stock actuel'),
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text=_('Stock actuel en kg (calculé automatiquement)')
    )
    
    # Audit
    date_mise_a_jour = models.DateTimeField(
        _('Date de mise à jour'),
        auto_now=True,
        help_text=_('Date et heure de la dernière mise à jour')
    )
    heure_mise_a_jour = models.TimeField(
        _('Heure de mise à jour'),
        auto_now=True,
        help_text=_('Heure de la dernière mise à jour')
    )
    operateur_mise_a_jour = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='stocks_mis_a_jour',
        verbose_name=_('Opérateur de mise à jour'),
        help_text=_('Utilisateur qui a effectué la dernière mise à jour')
    )
    
    # Informations complémentaires
    stock_minimum = models.DecimalField(
        _('Stock minimum'),
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Stock minimum d\'alerte en kg')
    )
    stock_maximum = models.DecimalField(
        _('Stock maximum'),
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(0)],
        help_text=_('Stock maximum en kg')
    )
    statut = models.CharField(
        _('Statut'),
        max_length=20,
        choices=[
            ('ACTIF', _('Actif')),
            ('INACTIF', _('Inactif')),
            ('BLOQUE', _('Bloqué')),
        ],
        default='ACTIF',
        help_text=_('Statut du stock')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Stock')
        verbose_name_plural = _('Stocks')
        unique_together = ['produit', 'magasin']
        ordering = ['produit', 'magasin']
        indexes = [
            models.Index(fields=['produit', 'magasin']),
            models.Index(fields=['stock_actuel']),
            models.Index(fields=['date_mise_a_jour']),
            models.Index(fields=['statut']),
        ]
    
    def __str__(self):
        return f"{self.produit.nom} - {self.magasin.nom} ({self.stock_actuel} kg)"
    
    def save(self, *args, **kwargs):
        """Calculer automatiquement le stock actuel."""
        self.stock_actuel = self.quantite_entree - self.quantite_sortie
        super().save(*args, **kwargs)
    
    def ajouter_quantite(self, quantite, user=None):
        """Ajouter une quantité au stock."""
        self.quantite_entree += quantite
        self.operateur_mise_a_jour = user
        self.save()
    
    def retirer_quantite(self, quantite, user=None):
        """Retirer une quantité du stock."""
        if self.stock_actuel >= quantite:
            self.quantite_sortie += quantite
            self.operateur_mise_a_jour = user
            self.save()
            return True
        return False
    
    @property
    def niveau_stock(self):
        """Déterminer le niveau du stock."""
        from decimal import Decimal
        if self.stock_minimum and self.stock_actuel <= self.stock_minimum:
            return 'CRITIQUE'
        elif self.stock_maximum and self.stock_actuel >= self.stock_maximum:
            return 'PLEIN'
        elif self.stock_minimum and self.stock_actuel <= self.stock_minimum * Decimal('1.2'):
            return 'FAIBLE'
        else:
            return 'NORMAL'


class MouvementStock(models.Model):
    """Modèle pour tracer tous les mouvements de stock."""
    
    SENS_CHOICES = [
        ('ENTREE', _('Entrée')),
        ('SORTIE', _('Sortie')),
    ]
    
    TYPE_SORTIE_CHOICES = [
        ('MAGASIN', _('Vers magasin')),
        ('DEPOT', _('Vers dépôt')),
        ('USINE', _('Vers usine')),
        ('CLIENT', _('Vers client')),
        ('REBUS', _('Mise au rebut')),
        ('AUTRE', _('Autre')),
    ]
    
    # Référence unique
    reference = models.CharField(
        _('Référence'),
        max_length=50,
        unique=True,
        help_text=_('Référence unique du mouvement')
    )
    
    # Relations
    produit = models.ForeignKey(
        Produit,
        on_delete=models.CASCADE,
        related_name='mouvements_stock',
        verbose_name=_('Produit'),
        help_text=_('Produit concerné par le mouvement')
    )
    pesee = models.ForeignKey(
        Pesee,
        on_delete=models.CASCADE,
        related_name='mouvements_stock',
        verbose_name=_('Pesée'),
        help_text=_('Pesée associée au mouvement (optionnelle hors pesée)'),
        null=True,
        blank=True,
    )
    lot = models.ForeignKey(
        'Lot',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mouvements_stock',
        verbose_name=_('Lot'),
    )
    type_mouvement = models.CharField(
        _('Type de mouvement'),
        max_length=30,
        blank=True,
        default='PESEE',
        help_text=_('PESEE, MISE_EN_MAGASIN, TRANSFERT, VENTE, AJUSTEMENT…'),
    )
    
    # Magasins
    magasin_source = models.ForeignKey(
        Magasin,
        on_delete=models.CASCADE,
        related_name='mouvements_sortie',
        null=True,
        blank=True,
        verbose_name=_('Magasin source'),
        help_text=_('Magasin source (pour les sorties et transferts)')
    )
    magasin_destination = models.ForeignKey(
        Magasin,
        on_delete=models.CASCADE,
        related_name='mouvements_entree',
        null=True,
        blank=True,
        verbose_name=_('Magasin destination'),
        help_text=_('Magasin de destination (pour les entrées et transferts)')
    )
    
    # Détails du mouvement
    sens = models.CharField(
        _('Sens'),
        max_length=10,
        choices=SENS_CHOICES,
        help_text=_('Sens du mouvement (entrée ou sortie)')
    )
    type_sortie = models.CharField(
        _('Type de sortie'),
        max_length=20,
        choices=TYPE_SORTIE_CHOICES,
        null=True,
        blank=True,
        help_text=_('Type de sortie (si applicable)')
    )
    quantite = models.DecimalField(
        _('Quantité'),
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text=_('Quantité en kg')
    )
    
    # Audit
    date_mouvement = models.DateTimeField(
        _('Date du mouvement'),
        auto_now_add=True,
        help_text=_('Date et heure du mouvement')
    )
    operateur = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='mouvements_stock_effectues',
        verbose_name=_('Opérateur'),
        help_text=_('Utilisateur qui a effectué le mouvement')
    )
    
    # Informations complémentaires
    observations = models.TextField(
        _('Observations'),
        blank=True,
        help_text=_('Observations sur le mouvement')
    )
    numero_lot = models.CharField(
        _('Numéro de lot'),
        max_length=50,
        blank=True,
        help_text=_('Numéro de lot du produit')
    )
    numero_transfert = models.CharField(
        _('Numéro de transfert'),
        max_length=50,
        blank=True,
        help_text=_('Numéro de transfert (si applicable)')
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = _('Mouvement de stock')
        verbose_name_plural = _('Mouvements de stock')
        ordering = ['-date_mouvement']
        indexes = [
            models.Index(fields=['produit', 'magasin_source']),
            models.Index(fields=['produit', 'magasin_destination']),
            models.Index(fields=['sens', 'date_mouvement']),
            models.Index(fields=['pesee']),
            models.Index(fields=['reference']),
        ]
    
    def __str__(self):
        return f"Mouvement {self.reference} - {self.produit.nom} ({self.sens})"
    
    def save(self, *args, **kwargs):
        """Générer une référence unique si nécessaire."""
        if not self.reference:
            import uuid
            from datetime import datetime
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            unique_id = str(uuid.uuid4())[:8].upper()
            self.reference = f"MOV-{timestamp}-{unique_id}"
        super().save(*args, **kwargs)
    
    def mettre_a_jour_stock(self):
        """Mettre à jour le stock correspondant."""
        if self.sens == 'ENTREE' and self.magasin_destination:
            stock, created = Stock.objects.get_or_create(
                produit=self.produit,
                magasin=self.magasin_destination,
                defaults={
                    'quantite_entree': 0,
                    'quantite_sortie': 0,
                    'stock_actuel': 0,
                }
            )
            stock.ajouter_quantite(self.quantite, self.operateur)
            
        elif self.sens == 'SORTIE' and self.magasin_source:
            try:
                stock = Stock.objects.get(
                    produit=self.produit,
                    magasin=self.magasin_source
                )
                stock.retirer_quantite(self.quantite, self.operateur)
            except Stock.DoesNotExist:
                # Créer un stock avec quantité négative si nécessaire
                Stock.objects.create(
                    produit=self.produit,
                    magasin=self.magasin_source,
                    quantite_entree=0,
                    quantite_sortie=self.quantite,
                    stock_actuel=-self.quantite,
                    operateur_mise_a_jour=self.operateur
                )


# ============================================================================
# MODÈLES DE GESTION DES PERMISSIONS
# ============================================================================
# Les modèles Permission et RolePermission sont maintenant dans accounts.models


# Le modèle UserRole a été déplacé vers accounts.models


class PermissionLog(models.Model):
    """Modèle pour logger les actions liées aux permissions."""
    
    ACTION_CHOICES = [
        ('GRANT', 'Accordé'),
        ('REVOKE', 'Révoqué'),
        ('ASSIGN_ROLE', 'Rôle assigné'),
        ('REMOVE_ROLE', 'Rôle retiré'),
        ('ACCESS_DENIED', 'Accès refusé'),
        ('ACCESS_GRANTED', 'Accès accordé'),
    ]
    
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='permission_logs'
    )
    action = models.CharField(
        max_length=20,
        choices=ACTION_CHOICES
    )
    permission = models.ForeignKey(
        'accounts.Permission',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    role = models.ForeignKey(
        'accounts.Role',
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )
    target_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='target_permission_logs',
        help_text="Utilisateur cible de l'action"
    )
    details = models.JSONField(
        default=dict,
        help_text="Détails supplémentaires de l'action"
    )
    ip_address = models.GenericIPAddressField(
        null=True,
        blank=True
    )
    user_agent = models.TextField(
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Log de permission"
        verbose_name_plural = "Logs de permissions"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.action} - {self.created_at}"


class AutocompleteValue(models.Model):
    """Modèle pour stocker les valeurs d'autocomplétion (provenance, destination, etc.)"""
    
    TYPE_CHOICES = [
        ('provenance', _('Provenance')),
        ('destination', _('Destination')),
    ]
    
    type = models.CharField(
        _('Type'),
        max_length=20,
        choices=TYPE_CHOICES,
        help_text=_('Type de valeur d\'autocomplétion')
    )
    value = models.CharField(
        _('Valeur'),
        max_length=200,
        help_text=_('Valeur à proposer en autocomplétion')
    )
    tenant = models.ForeignKey(
        'sitesmgmt.Tenant',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='autocomplete_values',
        verbose_name=_('Tenant'),
        help_text=_('Tenant associé (optionnel pour valeurs globales)')
    )
    site = models.ForeignKey(
        'sitesmgmt.Site',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='autocomplete_values',
        verbose_name=_('Site'),
        help_text=_('Site associé (optionnel pour valeurs globales)')
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_autocomplete_values',
        verbose_name=_('Créé par'),
        help_text=_('Utilisateur qui a créé cette valeur')
    )
    usage_count = models.IntegerField(
        _('Nombre d\'utilisations'),
        default=0,
        help_text=_('Nombre de fois que cette valeur a été utilisée')
    )
    last_used_at = models.DateTimeField(
        _('Dernière utilisation'),
        null=True,
        blank=True,
        help_text=_('Date et heure de la dernière utilisation')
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
        verbose_name = _('Valeur d\'autocomplétion')
        verbose_name_plural = _('Valeurs d\'autocomplétion')
        unique_together = [['type', 'value', 'tenant', 'site']]
        indexes = [
            models.Index(fields=['type', 'value']),
            models.Index(fields=['type', 'tenant', 'site']),
            models.Index(fields=['type', '-usage_count', '-last_used_at']),
        ]
        ordering = ['-usage_count', '-last_used_at', 'value']
    
    def __str__(self):
        return f"{self.get_type_display()}: {self.value}"
    
    def increment_usage(self):
        """Incrémenter le compteur d'utilisation et mettre à jour la date"""
        self.usage_count += 1
        self.last_used_at = timezone.now()
        self.save(update_fields=['usage_count', 'last_used_at'])


# Traçabilité : lots, workflows, stocks lot, transferts, commerce
from .traceability_models import *  # noqa: E402,F401,F403

