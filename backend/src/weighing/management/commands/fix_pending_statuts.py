from django.core.management.base import BaseCommand

from weighing.statut_repair import repair_pending_pesees_statuts


class Command(BaseCommand):
    help = (
        "Replace le 1er poids des pesées en attente depuis tare vers brut, "
        "remet le processus en standard, et rétablit BRUT_ENREGISTRE / EN_ATTENTE_TARE."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='Affiche les corrections sans écrire en base',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']
        result = repair_pending_pesees_statuts(dry_run=dry_run)

        prefix = '[DRY-RUN] ' if dry_run else ''
        self.stdout.write(
            f"{prefix}Corrigées: {result['total']} "
            f"(Brut enregistré: {result['restored_brut']}, "
            f"En attente tare: {result['restored_attente_tare']}, "
            f"poids tare→brut: {result.get('swapped_tare_to_brut', 0)}, "
            f"ignorées: {result['skipped']})"
        )
        for item in result['details'][:50]:
            self.stdout.write(
                f"  - {item['reference']} (id={item['id']}): {item['from']} → {item['to']}"
            )
        if len(result['details']) > 50:
            self.stdout.write(f"  ... et {len(result['details']) - 50} autres")
