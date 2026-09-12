import os
import sys
import django

# Configuration Django
sys.path.append('/app/src')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'pont_bascule.settings')
django.setup()

from weighing.models import MouvementStock
from weighing.stock_serializers import MouvementStockSerializer

print('=== Test des mouvements de stock avec informations complètes ===')
mouvements = MouvementStock.objects.select_related('produit', 'pesee', 'magasin_source', 'magasin_destination', 'operateur').all()[:2]

for mouvement in mouvements:
    print(f'Mouvement {mouvement.id}:')
    print(f'  Produit: {mouvement.produit.nom if mouvement.produit else None}')
    print(f'  Opérateur: {mouvement.operateur.username if mouvement.operateur else None}')
    print(f'  Date: {mouvement.date_mouvement}')
    
    serializer = MouvementStockSerializer(mouvement)
    data = serializer.data
    print(f'  Serializer produit_nom: {data.get("produit_nom")}')
    print(f'  Serializer produit_type_display: {data.get("produit_type_display")}')
    print(f'  Serializer produit_categorie: {data.get("produit_categorie")}')
    print(f'  Serializer produit_description: {data.get("produit_description")}')
    print(f'  Serializer pesee_poids_net: {data.get("pesee_poids_net")}')
    print(f'  Serializer operateur_nom: {data.get("operateur_nom")}')
    print(f'  Serializer operateur_email: {data.get("operateur_email")}')
    print(f'  Serializer date_display: {data.get("date_mouvement_display")}')
    print('---')
