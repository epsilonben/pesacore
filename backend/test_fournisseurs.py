#!/usr/bin/env python3
"""
Script de test pour vérifier la gestion des fournisseurs
"""

import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.core.settings')
django.setup()

from src.weighing.models import Fournisseur
from django.core.management import execute_from_command_line

def test_fournisseurs():
    """Test de création et gestion des fournisseurs"""
    print("🧪 Test de gestion des fournisseurs")
    print("=" * 50)
    
    # Vérifier si des fournisseurs existent déjà
    existing_count = Fournisseur.objects.count()
    print(f"📊 Nombre de fournisseurs existants : {existing_count}")
    
    if existing_count > 0:
        print("\n📋 Fournisseurs existants :")
        for fournisseur in Fournisseur.objects.all()[:5]:  # Afficher les 5 premiers
            print(f"  - ID: {fournisseur.id}, Nom: {fournisseur.nom}, Type: {fournisseur.type}")
    
    # Créer un fournisseur de test
    print("\n➕ Création d'un fournisseur de test...")
    try:
        fournisseur_test = Fournisseur.objects.create(
            nom="Fournisseur Test",
            type="producteur",
            adresse="123 Rue Test, Ville Test",
            telephone="01 23 45 67 89",
            email="test@fournisseur.com",
            secteur="cereales",
            statut="actif"
        )
        print(f"✅ Fournisseur créé avec succès : {fournisseur_test.nom} (ID: {fournisseur_test.id})")
        
        # Vérifier la création
        fournisseur_recupere = Fournisseur.objects.get(id=fournisseur_test.id)
        print(f"🔍 Vérification : {fournisseur_recupere.nom} - {fournisseur_recupere.type} - {fournisseur_recupere.secteur}")
        
        # Test de mise à jour
        fournisseur_recupere.nom = "Fournisseur Test Modifié"
        fournisseur_recupere.save()
        print(f"✏️  Mise à jour réussie : {fournisseur_recupere.nom}")
        
        # Test de suppression
        fournisseur_recupere.delete()
        print("🗑️  Suppression réussie")
        
        print("\n🎉 Tous les tests sont passés avec succès !")
        
    except Exception as e:
        print(f"❌ Erreur lors du test : {e}")
        return False
    
    return True

def main():
    """Fonction principale"""
    print("🚀 Démarrage des tests de gestion des fournisseurs")
    
    try:
        success = test_fournisseurs()
        if success:
            print("\n✅ Tests terminés avec succès")
            sys.exit(0)
        else:
            print("\n❌ Tests échoués")
            sys.exit(1)
    except Exception as e:
        print(f"\n💥 Erreur fatale : {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
