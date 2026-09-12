# Generated manually to update WebSocket endpoints

from django.db import migrations

def update_ws_urls(apps, schema_editor):
    """
    Met a jour toutes les URLs WebSocket de /weight vers /weigh/stream
    """
    PontBascule = apps.get_model('pont_bascule', 'PontBascule')
    
    # Mettre a jour tous les ponts bascule qui ont l'ancienne URL
    ponts_to_update = PontBascule.objects.filter(ws_url='ws://127.0.0.1:9090/weight')
    
    for pont in ponts_to_update:
        pont.ws_url = 'ws://127.0.0.1:9091/weigh/stream'
        pont.save()
    
    print(f"✅ {ponts_to_update.count()} pont(s) bascule mis(es) a jour avec la nouvelle URL WebSocket")

def reverse_update_ws_urls(apps, schema_editor):
    """
    Remet l'ancienne URL (pour rollback)
    """
    PontBascule = apps.get_model('pont_bascule', 'PontBascule')
    
    ponts_to_revert = PontBascule.objects.filter(ws_url='ws://127.0.0.1:9091/weigh/stream')
    
    for pont in ponts_to_revert:
        pont.ws_url = 'ws://127.0.0.1:9090/weight'
        pont.save()
    
    print(f"🔄 {ponts_to_revert.count()} pont(s) bascule remis(es) à l'ancienne URL WebSocket")

class Migration(migrations.Migration):

    dependencies = [
        ('pont_bascule', '0001_initial'),  # Ajustez selon votre derniere migration
    ]

    operations = [
        migrations.RunPython(update_ws_urls, reverse_update_ws_urls),
    ]
