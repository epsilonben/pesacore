#!/usr/bin/env python
"""
Script de test pour la création d'un pont bascule
"""
import os
import sys
import django

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings')
django.setup()

from pont_bascule.models import PontBascule
from sitesmgmt.models import Tenant, Site
from django.core.exceptions import ValidationError

def test_pont_bascule_creation():
    """Test de création d'un pont bascule avec données minimales"""
    
    try:
        # Récupérer un tenant et un site existants
        tenant = Tenant.objects.first()
        site = Site.objects.first()
        
        if not tenant:
            print("❌ Aucun tenant trouvé")
            return
        
        if not site:
            print("❌ Aucun site trouvé")
            return
        
        print(f"✅ Tenant: {tenant.name} (ID: {tenant.id})")
        print(f"✅ Site: {site.name} (ID: {site.id})")
        
        # Données minimales pour la création
        pont_data = {
            'name': 'Pont Test',
            'tenant': tenant,
            'site': site,
            'location': 'Zone Test',
            'description': 'Pont de test pour débogage'
        }
        
        print(f"📝 Données à créer: {pont_data}")
        
        # Créer le pont bascule
        pont = PontBascule(**pont_data)
        
        # Valider le modèle
        pont.full_clean()
        print("✅ Validation du modèle réussie")
        
        # Sauvegarder
        pont.save()
        print(f"✅ Pont bascule créé avec succès! ID: {pont.id}, Code: {pont.code}")
        
        # Afficher les détails
        print(f"   - Nom: {pont.name}")
        print(f"   - Code: {pont.code}")
        print(f"   - Tenant: {pont.tenant.name}")
        print(f"   - Site: {pont.site.name}")
        print(f"   - Statut: {pont.status}")
        print(f"   - API Secret Key: {pont.api_secret_key[:20]}...")
        
        # Nettoyer
        pont.delete()
        print("✅ Pont de test supprimé")
        
    except ValidationError as e:
        print(f"❌ Erreur de validation: {e}")
        print(f"   Détails: {e.message_dict}")
    except Exception as e:
        print(f"❌ Erreur inattendue: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_pont_bascule_creation()
