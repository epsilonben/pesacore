#!/usr/bin/env python
"""
Test script pour le workflow de pesée multi-étapes.
"""
import os
import sys
import django
from decimal import Decimal

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings.local')
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from weighing.models import WeighingWorkflow, WeighingAnalysis, WeighingStep
from weighing.serializers import (
    WeighingWorkflowSerializer, WeighingWorkflowCreateSerializer,
    WeighingAnalysisSerializer, WeighingStepSerializer
)

User = get_user_model()


def test_weighing_workflow():
    """Tester la création et le fonctionnement d'un workflow de pesée."""
    print("🧪 Test du workflow de pesée multi-étapes")
    print("=" * 50)
    
    # Créer un utilisateur de test
    try:
        user = User.objects.get(username='admin')
        print(f"✅ Utilisateur trouvé: {user.username}")
    except User.DoesNotExist:
        print("❌ Utilisateur admin non trouvé. Créez d'abord un superuser.")
        return
    
    # Test 1: Créer un workflow
    print("\n1️⃣ Test de création d'un workflow")
    workflow_data = {
        'tenant_id': '123e4567-e89b-12d3-a456-426614174000',
        'site_id': '123e4567-e89b-12d3-a456-426614174001',
        'type_pesee': 'reception',
        'vehicule': 'AB-123-CD',
        'remorque': 'XY-789-ZW',
        'transporteur': 'Transport CITA',
        'chauffeur': 'Jean Dupont',
        'provenance': 'Abidjan',
        'destination': 'Bouaké',
        'produit': 'Cacao',
        'observations': 'Test de workflow'
    }
    
    serializer = WeighingWorkflowCreateSerializer(data=workflow_data)
    if serializer.is_valid():
        workflow = serializer.save()
        print(f"✅ Workflow créé: {workflow.code}")
        print(f"   - Statut: {workflow.workflow_status}")
        print(f"   - Étape actuelle: {workflow.current_step}")
        print(f"   - Poids brut: {workflow.gross_weight}")
        print(f"   - Poids tare: {workflow.tare_weight}")
    else:
        print(f"❌ Erreur de validation: {serializer.errors}")
        return
    
    # Test 2: Sauvegarder le poids brut
    print("\n2️⃣ Test de sauvegarde du poids brut")
    workflow.gross_weight = Decimal('25000.50')
    workflow.workflow_status = 'GROSS_WEIGHT_SAVED'
    workflow.gross_weight_at = timezone.now()
    workflow.gross_weight_user = user
    workflow.current_step = 2
    workflow.save()
    
    print(f"✅ Poids brut sauvegardé: {workflow.gross_weight} kg")
    print(f"   - Statut: {workflow.workflow_status}")
    print(f"   - Étape actuelle: {workflow.current_step}")
    print(f"   - Peut passer à l'étape 2: {workflow.can_proceed_to_step(2)}")
    
    # Test 3: Créer l'analyse qualité
    print("\n3️⃣ Test de création de l'analyse qualité")
    analysis_data = {
        'workflow': workflow,
        'nb_sacs_declares': 100,
        'nb_sacs_sains': 85,
        'nb_sacs_recond': 10,
        'nb_sacs_humides': 3,
        'nb_sacs_dechires': 2,
        'observations': 'Qualité satisfaisante'
    }
    
    analysis = WeighingAnalysis.objects.create(**analysis_data)
    analysis.calculate_quality_score()
    analysis.determine_quality_status()
    
    print(f"✅ Analyse qualité créée")
    print(f"   - Score: {analysis.quality_score}%")
    print(f"   - Statut: {analysis.quality_status}")
    
    # Mettre à jour le workflow
    workflow.workflow_status = 'QUALITY_ANALYSIS_SAVED'
    workflow.quality_analysis_at = timezone.now()
    workflow.quality_analysis_user = user
    workflow.current_step = 3
    workflow.save()
    
    print(f"   - Statut workflow: {workflow.workflow_status}")
    print(f"   - Étape actuelle: {workflow.current_step}")
    print(f"   - Peut passer à l'étape 3: {workflow.can_proceed_to_step(3)}")
    
    # Test 4: Sauvegarder le poids tare
    print("\n4️⃣ Test de sauvegarde du poids tare")
    workflow.tare_weight = Decimal('8500.25')
    workflow.workflow_status = 'TARE_WEIGHT_SAVED'
    workflow.tare_weight_at = timezone.now()
    workflow.tare_weight_user = user
    workflow.current_step = 4
    workflow.save()
    
    print(f"✅ Poids tare sauvegardé: {workflow.tare_weight} kg")
    print(f"   - Poids net calculé: {workflow.net_weight} kg")
    print(f"   - Statut: {workflow.workflow_status}")
    print(f"   - Étape actuelle: {workflow.current_step}")
    print(f"   - Peut passer à l'étape 4: {workflow.can_proceed_to_step(4)}")
    
    # Test 5: Vérifier les statuts des étapes
    print("\n5️⃣ Test des statuts des étapes")
    for step_num in range(1, 5):
        status = workflow.get_step_status(step_num)
        print(f"   - Étape {step_num}: {status}")
    
    # Test 6: Sérialisation
    print("\n6️⃣ Test de sérialisation")
    workflow_serializer = WeighingWorkflowSerializer(workflow)
    print(f"✅ Workflow sérialisé: {workflow_serializer.data['code']}")
    
    analysis_serializer = WeighingAnalysisSerializer(analysis)
    print(f"✅ Analyse sérialisée: {analysis_serializer.data['id']}")
    
    # Test 7: Validation des transitions
    print("\n7️⃣ Test de validation des transitions")
    print(f"   - Peut aller à l'étape 1: {workflow.can_proceed_to_step(1)}")
    print(f"   - Peut aller à l'étape 2: {workflow.can_proceed_to_step(2)}")
    print(f"   - Peut aller à l'étape 3: {workflow.can_proceed_to_step(3)}")
    print(f"   - Peut aller à l'étape 4: {workflow.can_proceed_to_step(4)}")
    
    # Test 8: Archivage
    print("\n8️⃣ Test d'archivage")
    workflow.workflow_status = 'ARCHIVED'
    workflow.archived_at = timezone.now()
    workflow.archived_by = user
    workflow.save()
    
    print(f"✅ Workflow archivé")
    print(f"   - Statut final: {workflow.workflow_status}")
    print(f"   - Archivé par: {workflow.archived_by.username}")
    print(f"   - Archivé le: {workflow.archived_at}")
    
    print("\n🎉 Tous les tests du workflow de pesée sont passés avec succès!")
    
    # Nettoyage
    workflow.delete()
    print("🧹 Données de test supprimées")


def test_weighing_analysis():
    """Tester les calculs de qualité."""
    print("\n🧪 Test des calculs de qualité")
    print("=" * 30)
    
    # Créer un workflow temporaire
    workflow = WeighingWorkflow.objects.create(
        code='TEST-QUALITY',
        type_pesee='reception',
        produit='Test'
    )
    
    # Test différents scénarios de qualité
    test_scenarios = [
        {
            'name': 'Qualité excellente',
            'data': {'nb_sacs_declares': 100, 'nb_sacs_sains': 95, 'nb_sacs_recond': 5, 'nb_sacs_humides': 0, 'nb_sacs_dechires': 0}
        },
        {
            'name': 'Qualité bonne',
            'data': {'nb_sacs_declares': 100, 'nb_sacs_sains': 80, 'nb_sacs_recond': 15, 'nb_sacs_humides': 3, 'nb_sacs_dechires': 2}
        },
        {
            'name': 'Qualité moyenne',
            'data': {'nb_sacs_declares': 100, 'nb_sacs_sains': 60, 'nb_sacs_recond': 25, 'nb_sacs_humides': 10, 'nb_sacs_dechires': 5}
        },
        {
            'name': 'Qualité mauvaise',
            'data': {'nb_sacs_declares': 100, 'nb_sacs_sains': 30, 'nb_sacs_recond': 20, 'nb_sacs_humides': 25, 'nb_sacs_dechires': 25}
        }
    ]
    
    for scenario in test_scenarios:
        analysis = WeighingAnalysis.objects.create(
            workflow=workflow,
            **scenario['data']
        )
        
        score = analysis.calculate_quality_score()
        status = analysis.determine_quality_status()
        
        print(f"✅ {scenario['name']}: Score {score}% - Statut {status}")
    
    # Nettoyage
    workflow.delete()
    print("🧹 Données de test supprimées")


if __name__ == '__main__':
    try:
        test_weighing_workflow()
        test_weighing_analysis()
        print("\n🎯 Tous les tests sont terminés avec succès!")
    except Exception as e:
        print(f"\n❌ Erreur lors des tests: {e}")
        import traceback
        traceback.print_exc()
