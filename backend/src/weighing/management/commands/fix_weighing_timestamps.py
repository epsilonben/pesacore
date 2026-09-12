from datetime import timedelta

from django.core.management.base import BaseCommand

from weighing.models import Pesee


class Command(BaseCommand):
    help = (
        "Corrige les horodatages 1ère/2ème pesée quand ils sont absents "
        "ou identiques alors que les deux poids existent."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            '--apply',
            action='store_true',
            help='Écrit les corrections (sans ce flag : liste seulement)',
        )

    def handle(self, *args, **options):
        apply = options['apply']
        qs = Pesee.objects.filter(
            poids_brut__isnull=False,
            poids_tare__isnull=False,
        ).exclude(poids_brut__lte=0).exclude(poids_tare__lte=0)

        fixed = 0
        skipped = 0
        details = []

        for pesee in qs.iterator():
            premiere = pesee.date_heure_premiere_pesee
            deuxieme = pesee.date_heure_deuxieme_pesee
            fields = []

            first_fallback = pesee.date_heure or pesee.created_at
            if first_fallback is None:
                skipped += 1
                continue

            if premiere is None:
                pesee.date_heure_premiere_pesee = first_fallback
                premiere = first_fallback
                fields.append('date_heure_premiere_pesee')

            same = (
                deuxieme is None
                or abs((deuxieme - premiere).total_seconds()) < 1
            )
            if same:
                # Preferer updated_at s'il est nettement après la 1ère pesée
                candidate = pesee.updated_at
                if candidate and (candidate - premiere).total_seconds() >= 60:
                    pesee.date_heure_deuxieme_pesee = candidate
                else:
                    # Au minimum +1 minute pour ne pas afficher la même heure
                    pesee.date_heure_deuxieme_pesee = premiere + timedelta(minutes=1)
                fields.append('date_heure_deuxieme_pesee')

            if not fields:
                skipped += 1
                continue

            details.append({
                'id': pesee.id,
                'reference': pesee.reference,
                'premiere': str(pesee.date_heure_premiere_pesee),
                'deuxieme': str(pesee.date_heure_deuxieme_pesee),
                'fields': fields,
            })
            if apply:
                pesee.save(update_fields=fields)
            fixed += 1

        prefix = '' if apply else '[LISTE] '
        self.stdout.write(
            f"{prefix}Corrigées: {fixed} | ignorées: {skipped}"
        )
        for item in details[:80]:
            self.stdout.write(
                f"  - {item['reference']} (id={item['id']}): "
                f"1ère={item['premiere']} | 2ème={item['deuxieme']} "
                f"({', '.join(item['fields'])})"
            )
        if len(details) > 80:
            self.stdout.write(f"  ... et {len(details) - 80} autres")
        if not apply and fixed:
            self.stdout.write(
                "Pour appliquer: python manage.py fix_weighing_timestamps --apply"
            )
