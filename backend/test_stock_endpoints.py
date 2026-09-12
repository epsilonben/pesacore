#!/usr/bin/env python
"""
Script de test pour les nouveaux endpoints de rapports de stock.
"""
import os
import sys
import django
import requests
import json
from datetime import datetime, timedelta

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'src.core.settings')
django.setup()

from django.core.management import call_command
from src.weighing.models import Pesee, Stock, MouvementStock, Magasin, Produit, StatutPesee
from django.contrib.auth import get_user_model

User = get_user_model()

def test_stock_endpoints():
    """Test les nouveaux endpoints de stock."""
    print("🧪 Test des endpoints de rapports de stock")
    print("=" * 60)
    
    base_url = "http://localhost:8000/api/v1/weighing/api"
    
    # 1. Générer des données de test si nécessaire
    if not Stock.objects.exists():
        print("📊 Génération de données de test...")
        call_command('generate_stock_from_pesees', '--force')
    
    # 2. Test du rapport mensuel
    print("\n📅 Test du rapport mensuel...")
    try:
        response = requests.get(f"{base_url}/stocks/rapport-mensuel/?annee=2025")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Rapport mensuel: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de produits: {data['data']['nombre_produits']}")
        else:
            print(f"❌ Erreur rapport mensuel: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Erreur rapport mensuel: {e}")
    
    # 3. Test des mouvements quotidiens
    print("\n📊 Test des mouvements quotidiens...")
    try:
        date_debut = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        date_fin = datetime.now().strftime('%Y-%m-%d')
        
        response = requests.get(
            f"{base_url}/mouvements-stock/quotidiens/",
            params={'date_debut': date_debut, 'date_fin': date_fin}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Mouvements quotidiens: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de jours: {data['data']['periode']['nombre_jours']}")
        else:
            print(f"❌ Erreur mouvements quotidiens: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Erreur mouvements quotidiens: {e}")
    
    # 4. Test des enregistrements détaillés
    print("\n📋 Test des enregistrements détaillés...")
    try:
        date_debut = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
        date_fin = datetime.now().strftime('%Y-%m-%d')
        
        response = requests.get(
            f"{base_url}/mouvements-stock/detaille/",
            params={'date_debut': date_debut, 'date_fin': date_fin}
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Enregistrements détaillés: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Période: {data['data']['periode']}")
                print(f"   - Nombre de mouvements: {data['data']['periode']['nombre_mouvements']}")
        else:
            print(f"❌ Erreur enregistrements détaillés: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Erreur enregistrements détaillés: {e}")
    
    # 5. Test du statut de génération
    print("\n📊 Test du statut de génération...")
    try:
        response = requests.get(f"{base_url}/stocks/generation-status/")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Statut de génération: {data.get('message', 'Succès')}")
            if 'data' in data:
                print(f"   - Pesées complètes: {data['data']['pesees_completes']}")
                print(f"   - Stocks existants: {data['data']['stocks_existants']}")
                print(f"   - Mouvements existants: {data['data']['mouvements_existants']}")
        else:
            print(f"❌ Erreur statut de génération: {response.status_code} - {response.text}")
    except Exception as e:
        print(f"❌ Erreur statut de génération: {e}")
    
    print("\n🎉 Tests terminés!")

if __name__ == '__main__':
    test_stock_endpoints()
