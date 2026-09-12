from django.core.management.base import BaseCommand
from pont_bascule.models import PontBascule

class Command(BaseCommand):
    help = 'Met à jour les URLs WebSocket des ponts bascule de /weight vers /weigh/stream'

    def handle(self, *args, **options):
        self.stdout.write("🔍 Recherche des ponts bascule avec l'ancienne URL WebSocket...")
        
        # Trouver tous les ponts bascule avec l'ancienne URL
        ponts_to_update = PontBascule.objects.filter(ws_url='ws://127.0.0.1:9090/weight')
        
        if not ponts_to_update.exists():
            self.stdout.write(self.style.SUCCESS("✅ Aucun pont bascule à mettre à jour trouvé"))
            return
        
        self.stdout.write(f"📊 {ponts_to_update.count()} pont(s) bascule trouvé(s) avec l'ancienne URL")
        
        # Afficher les détails avant mise à jour
        for pont in ponts_to_update:
            self.stdout.write(f"  - {pont.name} (ID: {pont.id})")
            self.stdout.write(f"    Ancienne URL: {pont.ws_url}")
        
        # Effectuer la mise à jour
        updated_count = 0
        for pont in ponts_to_update:
            old_url = pont.ws_url
            pont.ws_url = 'ws://127.0.0.1:9091/weigh/stream'
            pont.save()
            
            self.stdout.write(f"✅ {pont.name}: {old_url} → {pont.ws_url}")
            updated_count += 1
        
        self.stdout.write(self.style.SUCCESS(f"\n🎉 Mise à jour terminée ! {updated_count} pont(s) bascule mis(es) à jour"))
        
        # Vérifier le résultat
        self.stdout.write("\n🔍 Vérification après mise à jour...")
        ponts = PontBascule.objects.all().order_by('name')
        
        for pont in ponts:
            if pont.ws_url == 'ws://127.0.0.1:9091/weigh/stream':
                self.stdout.write(self.style.SUCCESS(f"🟢 {pont.name}: {pont.ws_url}"))
            else:
                self.stdout.write(self.style.WARNING(f"🔴 {pont.name}: {pont.ws_url}"))
