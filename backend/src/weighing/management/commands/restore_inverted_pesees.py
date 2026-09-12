from django.core.management.base import BaseCommand, CommandError

from weighing.statut_repair import restore_inverted_pesees


class Command(BaseCommand):
    help = (
        "Retrouve et rétablit les pesées inversées dont le 1er poids (tare) "
        "a été déplacé dans brut par la réparation automatique."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply',
            action='store_true',
            help='Écrit les corrections (sans ce flag : liste seulement)',
        )
        parser.add_argument(
            '--auto',
            action='store_true',
            help='Ne rétablit que les pesées dont le brut ressemble à la tare du camion',
        )
        parser.add_argument(
            '--ids',
            type=str,
            default='',
            help='IDs à rétablir, séparés par des virgules (ex. 12,45,78)',
        )
        parser.add_argument(
            '--refs',
            type=str,
            default='',
            help='Références à rétablir, séparées par des virgules',
        )
        parser.add_argument(
            '--tolerance',
            type=float,
            default=0.25,
            help='Tolérance vs tare camion pour --auto (défaut 0.25 = 25%%)',
        )

    def handle(self, *args, **options):
        ids = [int(part) for part in options['ids'].split(',') if part.strip()]
        refs = [part.strip() for part in options['refs'].split(',') if part.strip()]
        apply = options['apply']
        auto = options['auto']

        if apply and not auto and not ids and not refs:
            raise CommandError(
                "Pour écrire en base, précisez --auto, --ids ou --refs "
                "(un simple listing se fait sans --apply)."
            )

        result = restore_inverted_pesees(
            ids=ids or None,
            references=refs or None,
            auto=auto,
            dry_run=not apply,
            tolerance=options['tolerance'],
        )

        prefix = '' if apply else '[LISTE] '
        if apply:
            self.stdout.write(
                f"Rétablies en parcours inversé: {result['restored']} "
                f"(ignorées: {result['skipped']})"
            )
        else:
            self.stdout.write(
                f"{prefix}Candidats: {result['candidates'] or result['restored']} "
                f"(probables inversées: {result['likely']}, ignorées: {result['skipped']})"
            )
            if result['candidates']:
                self.stdout.write(
                    "Les lignes 'probable=oui' peuvent être rétablies avec : "
                    "python manage.py restore_inverted_pesees --auto --apply"
                )

        for item in result['details']:
            likely = 'oui' if item.get('likely_inverted') else 'non'
            tare_ref = item.get('tare_reference') or 'n/a'
            source = item.get('tare_source') or '-'
            action = item.get('action')
            self.stdout.write(
                f"  - {item['reference']} (id={item['id']}) "
                f"brut={item.get('poids_brut')} tare_camion={tare_ref} ({source}) "
                f"probable={likely} action={action}"
            )
