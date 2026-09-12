"""
Signaux Django pour la gestion automatique des mouvements de stock
"""
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from .models import Pesee, MouvementStock, Magasin
import uuid
from datetime import datetime


@receiver(post_save, sender=Pesee)
def create_stock_movement_on_weighing_completion(sender, instance, created, **kwargs):
    """
    Créer automatiquement un mouvement de stock quand une pesée est mise en stock.
    NOTE: Ce signal ne devrait normalement pas être nécessaire car les mouvements
    sont créés manuellement dans la fonction mettre_en_stock. Il est conservé pour
    compatibilité mais ne devrait créer de mouvement que si aucun n'existe déjà.
    """
    # Ne traiter que si la pesée est mise en stock et n'est pas nouvellement créée
    if not created and instance.en_stock and instance.poids_net and instance.poids_net > 0:
        # Vérifier si un mouvement de stock existe déjà pour cette pesée
        # Si un mouvement existe déjà, ne pas en créer un nouveau (les mouvements sont créés manuellement)
        existing_movement = MouvementStock.objects.filter(pesee=instance).exists()
        
        if not existing_movement:
            # Ce signal ne devrait normalement pas créer de mouvement car ils sont créés
            # manuellement dans mettre_en_stock. On désactive cette création automatique
            # pour éviter les conflits et les mouvements avec le mauvais sens.
            # Si un mouvement doit être créé, il doit l'être via l'endpoint mettre-en-stock
            print(f"⚠️ Pesée {instance.reference} mise en stock mais aucun mouvement trouvé. "
                  f"Les mouvements doivent être créés via l'endpoint mettre-en-stock.")
            return
            
            # Code désactivé - les mouvements sont créés manuellement dans mettre_en_stock
            # Récupérer le magasin de destination (par défaut le premier magasin)
            # magasin_destination = Magasin.objects.first()
            # 
            # if magasin_destination:
            #     # Déterminer le sens selon le type de pesée
            #     if instance.type_pesee == 'reception':
            #         sens = 'ENTREE'
            #         magasin_dest = magasin_destination
            #         magasin_src = None
            #     elif instance.type_pesee == 'expedition':
            #         sens = 'SORTIE'
            #         magasin_src = magasin_destination  # Pour les expéditions, on utilise le magasin comme source
            #         magasin_dest = None
            #     else:
            #         # Pour les transferts, ne pas créer de mouvement automatique
            #         return
            #     
            #     # Générer une référence unique pour le mouvement
            #     timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            #     unique_id = str(uuid.uuid4())[:8].upper()
            #     reference = f"MOV-{timestamp}-{unique_id}"
            #     
            #     # Créer le mouvement de stock
            #     mouvement = MouvementStock.objects.create(
            #         reference=reference,
            #         produit=instance.produit,
            #         pesee=instance,
            #         magasin_destination=magasin_dest,
            #         magasin_source=magasin_src,
            #         sens=sens,
            #         quantite=float(instance.poids_net),
            #         operateur=instance.agent,
            #         observations=f"Mouvement automatique depuis la pesée {instance.reference}"
            #     )
            #     
            #     # Mettre à jour le stock
            #     mouvement.mettre_a_jour_stock()
            #     
            #     print(f"✅ Mouvement de stock créé automatiquement: {mouvement.reference}")
            # else:
            #     print("⚠️ Aucun magasin disponible pour créer le mouvement de stock")


@receiver(post_save, sender=Pesee)
def update_weighing_stock_status(sender, instance, created, **kwargs):
    """
    Mettre à jour automatiquement les champs de mise en stock
    """
    if not created and instance.en_stock:
        # Mettre à jour la date de mise en stock si elle n'est pas définie
        if not instance.date_mise_en_stock:
            instance.date_mise_en_stock = timezone.now()
            instance.save(update_fields=['date_mise_en_stock'])
