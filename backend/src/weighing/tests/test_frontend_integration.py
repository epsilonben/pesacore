"""
Tests d'intégration pour vérifier la compatibilité avec les données du frontend.
"""
import json
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from weighing.models import (
    Pesee, Camion, Chauffeur, Produit, Fournisseur,
    StatutPesee, TypeProduit
)
from pont_bascule.models import PontBascule
from sitesmgmt.models import Site, Tenant

User = get_user_model()


class FrontendIntegrationTestCase(TestCase):
    """Tests d'intégration avec les données du frontend."""
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Créer un utilisateur de test
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Créer un tenant et un site de test
        self.tenant = Tenant.objects.create(
            name='Test Tenant',
            code='TEST',
            )
        
        self.site = Site.objects.create(
            name='Test Site',
            code='TESTSITE',
            tenant=self.tenant,
            )
        
        # Créer un pont bascule de test
        self.pont_bascule = PontBascule.objects.create(
            name='Pont Test',
            site=self.site,
            tenant=self.tenant,
            status='active'
        )
        
        # Créer des données de test
        self.camion = Camion.objects.create(
            immatriculation='TEST123',
            marque='Test Marque',
            modele='Test Modèle',
            capacite=Decimal('20000.00'),
            proprietaire='Test Propriétaire'
        )
        
        self.chauffeur = Chauffeur.objects.create(
            nom='Test Chauffeur',
            prenom='Test Prénom',
            permis='TEST123456',
            telephone='+22501234567'
        )
        
        self.produit = Produit.objects.create(
            code='PROD001',
            nom='Test Produit',
            type=TypeProduit.ANACARDE,
            description='Produit de test'
        )
        
        self.fournisseur = Fournisseur.objects.create(
            code_supplier='FOURN001',
            nom='Test Fournisseur',
            cooperative='Test Cooperative',
            adresse='Test Adresse',
            contact='Test Contact',
            email='fournisseur@test.com'
        )
        
        # Client API
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        # URL de l'endpoint
        self.pesee_create_url = reverse('weighing:pesee-list')
    
    def test_frontend_data_structure_compatibility(self):
        """Test que l'endpoint accepte la structure de données exacte du frontend."""
        # Données exactes envoyées par le frontend (useWeighingWorkflow.ts)
        frontend_data = {
            'type_pesee': 'reception',
            'produit': self.produit.id,
            'vehicule': self.camion.id,  # ❌ Devrait être 'camion'
            'remorque': 999,
            'transporteur': 888,
            'chauffeur': self.chauffeur.id,
            'provenance': 'Test Provenance',
            'connaissement': 'TEST123',
            'destination': 'Test Destination',
            'magasin': 'Test Magasin',
            'numero_lot': 'LOT123',
            'client': 777,
            'fournisseur': self.fournisseur.id,
            'exportateur': 666,
            'numero_transfert': 'TRANS123',
            'sticker': 'STICKER123',
            'poids_brut': '1500.50',
            'statut': 'BRUT_ENREGISTRE',
            'observations': 'Test intégration frontend',
            'camion': self.camion.id,  # ✅ Champ correct
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_create_url, frontend_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que la pesée a été créée
        pesee = Pesee.objects.get(poids_brut=Decimal('1500.50'))
        
        # Vérifier les champs acceptés par le serializer
        self.assertEqual(pesee.poids_brut, Decimal('1500.50'))
        self.assertEqual(pesee.camion, self.camion)
        self.assertEqual(pesee.chauffeur, self.chauffeur)
        self.assertEqual(pesee.produit, self.produit)
        self.assertEqual(pesee.fournisseur, self.fournisseur)
        self.assertEqual(pesee.pont_bascule, self.pont_bascule)
        self.assertEqual(pesee.observations, 'Test intégration frontend')
        
        # Vérifier que les champs non acceptés ne sont pas sauvegardés
        self.assertEqual(pesee.statut, StatutPesee.EN_COURS)  # Valeur par défaut
        self.assertIsNone(pesee.type_pesee)
        self.assertIsNone(pesee.provenance)
        self.assertIsNone(pesee.destination)
        self.assertIsNone(pesee.magasin)
        self.assertIsNone(pesee.numero_lot)
        self.assertIsNone(pesee.numero_transfert)
        self.assertIsNone(pesee.sticker)
    
    def test_frontend_data_with_corrected_field_names(self):
        """Test avec les noms de champs corrigés pour le frontend."""
        # Données avec les noms de champs corrigés
        corrected_data = {
            'poids_brut': '2000.00',
            'observations': 'Test avec champs corrigés',
            'camion': self.camion.id,  # ✅ Nom correct
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_create_url, corrected_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        pesee = Pesee.objects.get(poids_brut=Decimal('2000.00'))
        self.assertEqual(pesee.poids_brut, Decimal('2000.00'))
        self.assertEqual(pesee.camion, self.camion)
        self.assertEqual(pesee.chauffeur, self.chauffeur)
        self.assertEqual(pesee.produit, self.produit)
        self.assertEqual(pesee.fournisseur, self.fournisseur)
        self.assertEqual(pesee.pont_bascule, self.pont_bascule)
    
    def test_frontend_data_validation_errors(self):
        """Test des erreurs de validation avec les données du frontend."""
        # Données avec des valeurs invalides
        invalid_data = {
            'poids_brut': '0',  # ❌ Poids invalide
            'camion': 99999,    # ❌ ID inexistant
            'chauffeur': 88888, # ❌ ID inexistant
            'produit': 77777,   # ❌ ID inexistant
            'fournisseur': 66666, # ❌ ID inexistant
            'pont_bascule': 55555 # ❌ ID inexistant
        }
        
        response = self.client.post(self.pesee_create_url, invalid_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Vérifier les erreurs spécifiques
        self.assertIn('poids_brut', response.data)
        self.assertIn('camion', response.data)
        self.assertIn('chauffeur', response.data)
        self.assertIn('produit', response.data)
        self.assertIn('fournisseur', response.data)
        self.assertIn('pont_bascule', response.data)
    
    def test_frontend_data_missing_required_fields(self):
        """Test avec des champs requis manquants."""
        # Données incomplètes
        incomplete_data = {
            'poids_brut': '1500.00'
            # Manque: camion, chauffeur, produit, fournisseur, pont_bascule
        }
        
        response = self.client.post(self.pesee_create_url, incomplete_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        
        # Vérifier que tous les champs requis sont mentionnés dans l'erreur
        required_fields = ['camion', 'chauffeur', 'produit', 'fournisseur', 'pont_bascule']
        for field in required_fields:
            self.assertIn(field, response.data)
    
    def test_frontend_data_with_extra_fields_ignored(self):
        """Test que les champs supplémentaires du frontend sont ignorés sans erreur."""
        # Données avec des champs supplémentaires
        extra_data = {
            'poids_brut': '2500.00',
            'observations': 'Test champs supplémentaires',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id,
            # Champs supplémentaires qui ne sont pas dans le serializer
            'champ_inexistant': 'valeur',
            'autre_champ': 123,
            'champ_complexe': {'nested': 'value'}
        }
        
        response = self.client.post(self.pesee_create_url, extra_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que la pesée a été créée
        pesee = Pesee.objects.get(poids_brut=Decimal('2500.00'))
        self.assertEqual(pesee.poids_brut, Decimal('2500.00'))
    
    def test_frontend_data_type_conversion(self):
        """Test de la conversion des types de données du frontend."""
        # Données avec différents types (comme envoyés par le frontend)
        type_test_data = {
            'poids_brut': '1500.50',  # String au lieu de Decimal
            'observations': 'Test types',
            'camion': str(self.camion.id),      # String au lieu de int
            'chauffeur': str(self.chauffeur.id), # String au lieu de int
            'produit': str(self.produit.id),    # String au lieu de int
            'fournisseur': str(self.fournisseur.id), # String au lieu de int
            'pont_bascule': str(self.pont_bascule.id) # String au lieu de int
        }
        
        response = self.client.post(self.pesee_create_url, type_test_data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que la conversion des types a fonctionné
        pesee = Pesee.objects.get(poids_brut=Decimal('1500.50'))
        self.assertEqual(pesee.poids_brut, Decimal('1500.50'))
        self.assertEqual(pesee.camion.id, self.camion.id)
        self.assertEqual(pesee.chauffeur.id, self.chauffeur.id)
        self.assertEqual(pesee.produit.id, self.produit.id)
        self.assertEqual(pesee.fournisseur.id, self.fournisseur.id)
        self.assertEqual(pesee.pont_bascule.id, self.pont_bascule.id)
    
    def test_frontend_data_workflow_simulation(self):
        """Test de simulation du workflow complet du frontend."""
        # Étape 1: Créer la pesée (poids brut)
        step1_data = {
            'poids_brut': '3000.00',
            'observations': 'Première pesée - poids brut',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response1 = self.client.post(self.pesee_create_url, step1_data, format='json')
        self.assertEqual(response1.status_code, status.HTTP_201_CREATED)
        
        pesee_id = response1.data['id']
        
        # Étape 2: Mettre à jour avec l'analyse qualité
        step2_data = {
            'observations_finales': 'Analyse qualité effectuée'
        }
        
        response2 = self.client.patch(
            reverse('weighing:pesee-detail', args=[pesee_id]),
            step2_data,
            format='json'
        )
        self.assertEqual(response2.status_code, status.HTTP_200_OK)
        
        # Étape 3: Mettre à jour avec le poids tare
        step3_data = {
            'poids_tare': '1000.00',
            'statut': 'COMPLETEE'
        }
        
        response3 = self.client.patch(
            reverse('weighing:pesee-detail', args=[pesee_id]),
            step3_data,
            format='json'
        )
        self.assertEqual(response3.status_code, status.HTTP_200_OK)
        
        # Vérifier l'état final
        pesee = Pesee.objects.get(id=pesee_id)
        self.assertEqual(pesee.poids_brut, Decimal('3000.00'))
        self.assertEqual(pesee.poids_tare, Decimal('1000.00'))
        self.assertEqual(pesee.poids_net, Decimal('2000.00'))  # Auto-calculé
        self.assertEqual(pesee.statut, StatutPesee.COMPLETEE)
        self.assertEqual(pesee.observations_finales, 'Analyse qualité effectuée')


class FrontendDataValidationTestCase(TestCase):
    """Tests de validation spécifiques aux données du frontend."""
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        
        # Créer un tenant et un site de test
        self.tenant = Tenant.objects.create(
            name='Test Tenant',
            code='TEST',
            )
        
        self.site = Site.objects.create(
            name='Test Site',
            code='TESTSITE',
            tenant=self.tenant,
            )
        
        self.pont_bascule = PontBascule.objects.create(
            name='Pont Test',
            site=self.site,
            tenant=self.tenant,
            status='active'
        )
        
        self.camion = Camion.objects.create(
            immatriculation='TEST123',
            marque='Test Marque',
            modele='Test Modèle',
            capacite=Decimal('20000.00'),
            proprietaire='Test Propriétaire'
        )
        
        self.chauffeur = Chauffeur.objects.create(
            nom='Test Chauffeur',
            prenom='Test Prénom',
            permis='TEST123456',
            telephone='+22501234567'
        )
        
        self.produit = Produit.objects.create(
            code='PROD001',
            nom='Test Produit',
            type=TypeProduit.ANACARDE,
            description='Produit de test'
        )
        
        self.fournisseur = Fournisseur.objects.create(
            code_supplier='FOURN001',
            nom='Test Fournisseur',
            cooperative='Test Cooperative',
            adresse='Test Adresse',
            contact='Test Contact',
            email='fournisseur@test.com'
        )
        
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        self.pesee_create_url = reverse('weighing:pesee-list')
    
    def test_frontend_data_edge_cases(self):
        """Test des cas limites avec les données du frontend."""
        # Cas limite: poids très grand
        large_weight_data = {
            'poids_brut': '999999.99',
            'observations': 'Test poids très grand',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_create_url, large_weight_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Cas limite: observations très longues
        long_obs_data = {
            'poids_brut': '1000.00',
            'observations': 'A' * 1000,  # Observations très longues
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_create_url, long_obs_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
    
    def test_frontend_data_special_characters(self):
        """Test avec des caractères spéciaux dans les données du frontend."""
        # Données avec caractères spéciaux
        special_char_data = {
            'poids_brut': '1500.00',
            'observations': 'Test avec caractères spéciaux: éèàçù€$£¥@#%&*()[]{}|\\/:;"\'<>,.?/~`',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_create_url, special_char_data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que les caractères spéciaux sont préservés
        pesee = Pesee.objects.get(poids_brut=Decimal('1500.00'))
        self.assertIn('éèàçù€$£¥@#%&*()[]{}|\\/:;"\'<>,.?/~`', pesee.observations)
