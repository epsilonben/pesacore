"""
Commande Django pour corriger les libellés des motifs de refoulement
Remplace les underscores (_) par des espaces dans les libellés
"""
from django.core.management.base import BaseCommand
from settings.models import PbSettings
import json


class Command(BaseCommand):
    help = 'Corrige les libellés des motifs de refoulement en remplaçant les underscores par des espaces'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Affiche les modifications sans les appliquer',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        
        try:
            # Récupérer le setting des motifs
            setting = PbSettings.objects.filter(setting_name='motif_refoulee').first()
            
            if not setting:
                self.stdout.write(
                    self.style.ERROR('❌ Aucun setting "motif_refoulee" trouvé dans la base de données')
                )
                return
            
            # Récupérer les motifs
            motifs = setting.get_json_value()
            
            if not isinstance(motifs, list):
                self.stdout.write(
                    self.style.ERROR('❌ Le format des motifs est invalide (attendu: liste)')
                )
                return
            
            self.stdout.write(f'📋 {len(motifs)} motifs trouvés')
            
            # Compter les modifications
            modified_count = 0
            modifications = []
            
            # Parcourir les motifs et corriger les libellés
            for index, motif in enumerate(motifs):
                if not isinstance(motif, dict):
                    continue
                
                original_libelle = motif.get('libelle', '')
                if not original_libelle:
                    continue
                
                # Remplacer les underscores par des espaces
                new_libelle = original_libelle.replace('_', ' ')
                
                if new_libelle != original_libelle:
                    modified_count += 1
                    modifications.append({
                        'index': index,
                        'id': motif.get('id', 'N/A'),
                        'original': original_libelle,
                        'new': new_libelle
                    })
                    motif['libelle'] = new_libelle
            
            # Afficher les modifications
            if modifications:
                self.stdout.write('\n📝 Modifications à appliquer:')
                for mod in modifications:
                    self.stdout.write(
                        f'  [{mod["id"]}] "{mod["original"]}" → "{mod["new"]}"'
                    )
            else:
                self.stdout.write(self.style.SUCCESS('✅ Aucune modification nécessaire'))
                return
            
            # Appliquer les modifications si ce n'est pas un dry-run
            if not dry_run:
                setting.set_json_value(motifs)
                setting.save()
                self.stdout.write(
                    self.style.SUCCESS(
                        f'\n✅ {modified_count} libellé(s) corrigé(s) avec succès !'
                    )
                )
            else:
                self.stdout.write(
                    self.style.WARNING(
                        f'\n⚠️  Mode dry-run: {modified_count} modification(s) seraient appliquées'
                    )
                )
                
        except Exception as e:
            self.stdout.write(
                self.style.ERROR(f'❌ Erreur lors de la correction: {str(e)}')
            )
            raise
