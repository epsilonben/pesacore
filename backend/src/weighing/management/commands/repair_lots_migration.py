"""
Répare un échec partiel de la migration 0069_lots_traceability.

Erreur typique au re-run migrate :
  duplicate key ... (typname)=(weighing_codesequenceconfig, ...)

Cause : CREATE TABLE a créé le type composite PG puis la transaction a été annulée.
"""
from django.core.management.base import BaseCommand
from django.db import connection


TRACEABILITY_TABLES = [
    'weighing_invoice',
    'weighing_salespathsteprun',
    'weighing_salesdossierline',
    'weighing_salesdossier',
    'weighing_tariffconfig',
    'weighing_magasintransferline',
    'weighing_magasintransfer',
    'weighing_stocklotmagasin',
    'weighing_traceabilitydocument',
    'weighing_lotpathsteprun',
    'weighing_lotpathrun',
    'weighing_weighingpathstepdef',
    'weighing_weighingpathversion',
    'weighing_weighingpathdefinition',
    'weighing_lotevent',
    'weighing_lot',
    'weighing_codesequencecounter',
    'weighing_codesequenceconfig',
]


class Command(BaseCommand):
    help = 'Supprime les restes partiels de 0069 avant un nouveau migrate (si 0069 non appliquée).'

    def add_arguments(self, parser):
        parser.add_argument(
            '--force',
            action='store_true',
            help='Exécuter même si 0069 est déjà enregistrée dans django_migrations (dangereux).',
        )

    def handle(self, *args, **options):
        from django.db.migrations.recorder import MigrationRecorder

        applied = MigrationRecorder.Migration.objects.filter(
            app='weighing', name='0069_lots_traceability'
        ).exists()

        if applied and not options['force']:
            self.stdout.write(self.style.WARNING(
                '0069_lots_traceability est déjà appliquée. Rien à faire. '
                'Relancez: python manage.py migrate weighing'
            ))
            return

        if applied and options['force']:
            self.stdout.write(self.style.WARNING('--force : suppression des tables traçabilité…'))

        with connection.cursor() as cursor:
            for table in TRACEABILITY_TABLES:
                cursor.execute(f'DROP TABLE IF EXISTS "{table}" CASCADE;')
            # Types composites orphelins (sans table)
            cursor.execute("""
                SELECT typname FROM pg_type t
                JOIN pg_namespace n ON n.oid = t.typnamespace
                WHERE n.nspname = 'public'
                  AND typname LIKE 'weighing_%'
                  AND typtype = 'c'
                  AND NOT EXISTS (
                    SELECT 1 FROM pg_class c
                    WHERE c.relname = t.typname AND c.relkind = 'r'
                  );
            """)
            orphans = [row[0] for row in cursor.fetchall()]
            for typname in orphans:
                cursor.execute(f'DROP TYPE IF EXISTS "{typname}" CASCADE;')

        if applied and options['force']:
            MigrationRecorder.Migration.objects.filter(
                app='weighing', name='0069_lots_traceability'
            ).delete()
            self.stdout.write(self.style.WARNING(
                'Entrée django_migrations 0069 supprimée — relancez: python manage.py migrate weighing'
            ))
        else:
            self.stdout.write(self.style.SUCCESS(
                'Nettoyage terminé. Relancez: python manage.py migrate weighing'
            ))