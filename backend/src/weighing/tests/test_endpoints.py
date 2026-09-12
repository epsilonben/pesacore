"""
Tests pour les endpoints de pesée avec les données envoyées par le frontend.
"""
import json
from decimal import Decimal
from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from rest_framework.test import APIClient
from rest_framework import status
from weighing.models import (
    Pesée, Camion, Chauffeur, Produit, Fournisseur,
    Remorque, Transporteur, Client, Exportateur,
    StatutPesée, TypeProduit
)
from pont_bascule.models import PontBascule
from sitesmgmt.models import Site, Tenant

User = get_user_model()


class PeséeEndpointsTestCase(TestCase):
    """Tests pour les endpoints de pesée."""
    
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
            code='TEST_SITE',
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
            capacité=Decimal('20000.00'),
            propriétaire='Test Propriétaire'
        )
        
        self.chauffeur = Chauffeur.objects.create(
            nom='Test Chauffeur',
            prénom='Test Prénom',
            permis='TEST123456',
            téléphone='+22501234567'
        )
        
        self.produit = Produit.objects.create(
            nom='Test Produit',
            type=TypeProduit.ANACARDE,
            description='Produit de test'
        )
        
        self.fournisseur = Fournisseur.objects.create(
            nom='Test Fournisseur',
            coopérative='Test Coopérative',
            adresse='Test Adresse',
            contact='Test Contact',
            email='fournisseur@test.com'
        )
        
        # Créer d'autres objets nécessaires
        self.remorque = Remorque.objects.create(
            immatriculation='REM123',
            marque='Test Remorque',
            modele='Test Modèle',
            statut='active'
        )
        
        self.transporteur = Transporteur.objects.create(
            nom='Test Transporteur',
            adresse='Test Adresse',
            telephone='+22501234567',
            email='transporteur@test.com',
            zone='Test Zone',
            statut='active'
        )
        
        self.client_obj = Client.objects.create(
            nom='Test Client',
            type='particulier',
            adresse='Test Adresse',
            telephone='+22501234567',
            email='client@test.com',
            secteur='Test Secteur',
            statut='active'
        )
        
        self.exportateur = Exportateur.objects.create(
            nom='Test Exportateur',
            type='entreprise',
            adresse='Test Adresse',
            telephone='+22501234567',
            email='exportateur@test.com',
            pays='Côte d\'Ivoire',
            zone='Test Zone',
            statut='active'
        )
        
        # Client API
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
        
        # URLs
        self.pesee_list_url = reverse('weighing:pesees-list')
        self.pesee_detail_url = reverse('weighing:pesees-detail', args=[1])
    
    def test_create_pesee_with_frontend_data_success(self):
        """Test de création d'une pesée avec les données du frontend (champs valides uniquement)."""
        # Données avec tous les champs du frontend
        data = {
            'type_pesee': 'reception',
            'produit': self.produit.id,
            'vehicule': self.camion.id,  # Alias pour camion
            'remorque': self.remorque.id,
            'transporteur': self.transporteur.id,
            'chauffeur': self.chauffeur.id,
            'provenance': 'Korhogo',
            'connaissement': '0155',
            'destination': 'Usine yakro',
            'magasin': 'Depot principal',
            'numero_lot': 'L585',
            'client': self.client_obj.id,
            'fournisseur': self.fournisseur.id,
            'exportateur': self.exportateur.id,
            'numero_transfert': '454545',
            'sticker': '',
            'poids_brut': 1093.54,
            'statut': 'BRUT_ENREGISTRE',
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_list_url, data, format='json')
        
        # Débogage en cas d'erreur
        if response.status_code != status.HTTP_201_CREATED:
            print(f"❌ Erreur {response.status_code}: {response.data}")
            print(f"📝 Données envoyées: {data}")
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Pesée.objects.filter(poids_brut=Decimal('1093.54')).exists())
        
        # Vérifier que la référence est auto-générée
        pesee = Pesée.objects.get(poids_brut=Decimal('1093.54'))
        self.assertIsNotNone(pesee.référence)
        self.assertEqual(pesee.statut, StatutPesée.BRUT_ENREGISTRE)
    
    def test_create_pesee_with_frontend_data_extra_fields_ignored(self):
        """Test que les champs supplémentaires du frontend sont ignorés."""
        # Données avec tous les champs du frontend (certains seront ignorés)
        data = {
            'type_pesee': 'reception',           # ❌ Ignoré par le serializer
            'produit': self.produit.id,          # ✅ Accepté
            'vehicule': self.camion.id,          # ❌ Ignoré (devrait être 'camion')
            'remorque': 999,                     # ❌ Ignoré
            'transporteur': 888,                 # ❌ Ignoré
            'chauffeur': self.chauffeur.id,      # ✅ Accepté
            'provenance': 'Test Provenance',     # ❌ Ignoré
            'connaissement': 'TEST123',          # ❌ Ignoré
            'destination': 'Test Destination',   # ❌ Ignoré
            'magasin': 'Test Magasin',           # ❌ Ignoré
            'numero_lot': 'LOT123',              # ❌ Ignoré
            'client': 777,                       # ❌ Ignoré
            'fournisseur': self.fournisseur.id,  # ✅ Accepté
            'exportateur': 666,                  # ❌ Ignoré
            'numero_transfert': 'TRANS123',      # ❌ Ignoré
            'sticker': 'STICKER123',             # ❌ Ignoré
            'poids_brut': '2000.00',            # ✅ Accepté
            'statut': 'BRUT_ENREGISTRE',        # ❌ Ignoré
            'observations': 'Test avec champs supplémentaires',
            'camion': self.camion.id,            # ✅ Accepté
            'pont_bascule': self.pont_bascule.id # ✅ Accepté
        }
        
        response = self.client.post(self.pesee_list_url, data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        
        # Vérifier que seuls les champs acceptés sont sauvegardés
        pesee = Pesée.objects.get(poids_brut=Decimal('2000.00'))
        self.assertEqual(pesee.poids_brut, Decimal('2000.00'))
        self.assertEqual(pesee.camion, self.camion)
        self.assertEqual(pesee.chauffeur, self.chauffeur)
        self.assertEqual(pesee.produit, self.produit)
        self.assertEqual(pesee.fournisseur, self.fournisseur)
        self.assertEqual(pesee.pont_bascule, self.pont_bascule)
        self.assertEqual(pesee.observations, 'Test avec champs supplémentaires')
        
        # Vérifier que les champs non acceptés ne sont pas sauvegardés
        self.assertEqual(pesee.statut, StatutPesée.EN_COURS)  # Valeur par défaut
        self.assertIsNone(pesee.type_pesee)  # Non sauvegardé
    
    def test_create_pesee_missing_required_fields(self):
        """Test de création d'une pesée avec des champs requis manquants."""
        # Données incomplètes (manque chauffeur et produit)
        data = {
            'poids_brut': '1500.50',
            'camion': self.camion.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_list_url, data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('chauffeur', response.data)
        self.assertIn('produit', response.data)
    
    def test_create_pesee_invalid_weight(self):
        """Test de création d'une pesée avec un poids invalide."""
        data = {
            'poids_brut': '0',  # Poids invalide (doit être > 0)
            'observations': 'Test poids invalide',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_list_url, data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('poids_brut', response.data)
    
    def test_create_pesee_duplicate_reference(self):
        """Test de création d'une pesée avec une référence dupliquée."""
        # Créer une première pesée
        pesee1 = Pesée.objects.create(
            référence='TEST001',
            poids_brut=Decimal('1000.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        # Essayer de créer une deuxième pesée avec la même référence
        data = {
            'référence': 'TEST001',  # Référence dupliquée
            'poids_brut': '2000.00',
            'camion': self.camion.id,
            'chauffeur': self.chauffeur.id,
            'produit': self.produit.id,
            'fournisseur': self.fournisseur.id,
            'pont_bascule': self.pont_bascule.id
        }
        
        response = self.client.post(self.pesee_list_url, data, format='json')
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('référence', response.data)
    
    def test_update_pesee_success(self):
        """Test de mise à jour d'une pesée existante."""
        # Créer une pesée
        pesee = Pesée.objects.create(
            référence='TEST002',
            poids_brut=Decimal('1000.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        # Données de mise à jour
        update_data = {
            'poids_tare': '500.00',
            'observations_finales': 'Pesée mise à jour avec succès',
            'statut': 'COMPLETEE'
        }
        
        response = self.client.patch(
            reverse('weighing:pesees-detail', args=[pesee.id]),
            update_data,
            format='json'
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        # Vérifier les mises à jour
        pesee.refresh_from_db()
        self.assertEqual(pesee.poids_tare, Decimal('500.00'))
        self.assertEqual(pesee.observations_finales, 'Pesée mise à jour avec succès')
        self.assertEqual(pesee.statut, StatutPesée.COMPLETEE)
        self.assertEqual(pesee.poids_net, Decimal('500.00'))  # Auto-calculé
    
    def test_update_pesee_completed_status_requires_tare(self):
        """Test que le statut COMPLETEE nécessite un poids tare."""
        # Créer une pesée
        pesee = Pesée.objects.create(
            référence='TEST003',
            poids_brut=Decimal('1000.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        # Essayer de marquer comme complétée sans poids tare
        update_data = {
            'statut': 'COMPLETEE'
        }
        
        response = self.client.patch(
            reverse('weighing:pesees-detail', args=[pesee.id]),
            update_data,
            format='json'
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('poids_tare', response.data)
    
    def test_list_pesees_success(self):
        """Test de récupération de la liste des pesées."""
        # Créer quelques pesées
        for i in range(3):
            Pesée.objects.create(
                référence=f'TEST{i:03d}',
                poids_brut=Decimal(f'{1000 + i * 100}.00'),
                camion=self.camion,
                chauffeur=self.chauffeur,
                produit=self.produit,
                fournisseur=self.fournisseur,
                pont_bascule=self.pont_bascule,
                agent=self.user
            )
        
        response = self.client.get(self.pesee_list_url)
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 3)
        
        # Vérifier la structure des données retournées
        first_pesee = response.data['results'][0]
        self.assertIn('id', first_pesee)
        self.assertIn('référence', first_pesee)
        self.assertIn('poids_brut', first_pesee)
        self.assertIn('camion_immatriculation', first_pesee)
        self.assertIn('chauffeur_nom', first_pesee)
    
    def test_retrieve_pesee_success(self):
        """Test de récupération d'une pesée spécifique."""
        # Créer une pesée
        pesee = Pesée.objects.create(
            référence='TEST004',
            poids_brut=Decimal('1500.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        response = self.client.get(
            reverse('weighing:pesees-detail', args=[pesee.id])
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['référence'], 'TEST004')
        self.assertEqual(response.data['poids_brut'], '1500.00')
    
    def test_delete_pesee_success(self):
        """Test de suppression d'une pesée."""
        # Créer une pesée
        pesee = Pesée.objects.create(
            référence='TEST005',
            poids_brut=Decimal('1000.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        response = self.client.delete(
            reverse('weighing:pesees-detail', args=[pesee.id])
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Pesée.objects.filter(id=pesee.id).exists())


class PeséeActionsTestCase(TestCase):
    """Tests pour les actions spéciales des pesées."""
    
    def setUp(self):
        """Configuration initiale pour les tests."""
        # Configuration similaire à PeséeEndpointsTestCase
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
            code='TEST_SITE',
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
            capacité=Decimal('20000.00'),
            propriétaire='Test Propriétaire'
        )
        
        self.chauffeur = Chauffeur.objects.create(
            nom='Test Chauffeur',
            prénom='Test Prénom',
            permis='TEST123456',
            téléphone='+22501234567'
        )
        
        self.produit = Produit.objects.create(
            nom='Test Produit',
            type=TypeProduit.ANACARDE,
            description='Produit de test'
        )
        
        self.fournisseur = Fournisseur.objects.create(
            nom='Test Fournisseur',
            coopérative='Test Coopérative',
            adresse='Test Adresse',
            contact='Test Contact',
            email='fournisseur@test.com'
        )
        
        self.client = APIClient()
        self.client.force_authenticate(user=self.user)
    
    def test_marquer_completee_success(self):
        """Test de marquage d'une pesée comme complétée."""
        # Créer une pesée avec poids tare
        pesee = Pesée.objects.create(
            référence='TEST006',
            poids_brut=Decimal('1000.00'),
            poids_tare=Decimal('500.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        response = self.client.post(
            reverse('weighing:pesee-marquer-completee', args=[pesee.id])
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        pesee.refresh_from_db()
        self.assertEqual(pesee.statut, StatutPesée.COMPLETEE)
    
    def test_ajouter_observation_success(self):
        """Test d'ajout d'observation à une pesée."""
        # Créer une pesée
        pesee = Pesée.objects.create(
            référence='TEST007',
            poids_brut=Decimal('1000.00'),
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        observation_data = {
            'observation': 'Nouvelle observation ajoutée'
        }
        
        response = self.client.post(
            reverse('weighing:pesee-ajouter-observation', args=[pesee.id]),
            observation_data,
            format='json'
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        
        pesee.refresh_from_db()
        self.assertIn('Nouvelle observation ajoutée', pesee.observations)
    
    def test_get_pesees_en_attente_tare_success(self):
        """Test de récupération des pesées en attente de tare."""
        # Créer des pesées avec différents statuts
        pesee1 = Pesée.objects.create(
            référence='TEST008',
            poids_brut=Decimal('1000.00'),
            status=StatutPesée.EN_ATTENTE_TARE,
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        pesee2 = Pesée.objects.create(
            référence='TEST009',
            poids_brut=Decimal('2000.00'),
            status=StatutPesée.COMPLETEE,
            camion=self.camion,
            chauffeur=self.chauffeur,
            produit=self.produit,
            fournisseur=self.fournisseur,
            pont_bascule=self.pont_bascule,
            agent=self.user
        )
        
        response = self.client.get(
            reverse('weighing:pesees-en-attente-tare')
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['référence'], 'TEST008')
    
    def test_get_statistiques_pesees_success(self):
        """Test de récupération des statistiques des pesées."""
        # Créer des pesées avec différents statuts
        for i in range(5):
            statut = StatutPesée.COMPLETEE if i < 3 else StatutPesée.EN_COURS
            Pesée.objects.create(
                référence=f'TEST{i:03d}',
                poids_brut=Decimal(f'{1000 + i * 100}.00'),
                status=statut,
                camion=self.camion,
                chauffeur=self.chauffeur,
                produit=self.produit,
                fournisseur=self.fournisseur,
                pont_bascule=self.pont_bascule,
                agent=self.user
            )
        
        response = self.client.get(
            reverse('weighing:pesees-statistiques')
        )
        
        # Vérifications
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('total_pesees', response.data)
        self.assertIn('pesees_completees', response.data)
        self.assertIn('pesees_en_cours', response.data)
        self.assertEqual(response.data['total_pesees'], 5)
        self.assertEqual(response.data['pesees_completees'], 3)
        self.assertEqual(response.data['pesees_en_cours'], 2)
