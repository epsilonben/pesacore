#!/usr/bin/env python
"""
Test simple de création de pont bascule
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.settings')
django.setup()

from pont_bascule.models import PontBascule
from sitesmgmt.models import Tenant, Site
from decimal import Decimal

def test_simple():
    tenant = Tenant.objects.first()
    site = Site.objects.first()
    
    print(f"Tenant: {tenant.id}")
    print(f"Site: {site.id}")
    
    # Test avec des valeurs explicites
    pont = PontBascule(
        name='Test Pont',
        tenant=tenant,
        site=site,
        stability_threshold=Decimal('0.0100')
    )
    
    print("Pont créé, validation...")
    pont.full_clean()
    print("Validation OK")
    
    pont.save()
    print(f"Pont sauvegardé: {pont.id}")
    
    # Nettoyer
    pont.delete()
    print("Nettoyé")

if __name__ == '__main__':
    test_simple()
