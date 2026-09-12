from django.db import migrations


def repair_statuts(apps, schema_editor):
    from weighing.statut_repair import repair_pending_pesees_statuts

    repair_pending_pesees_statuts(dry_run=False)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("weighing", "0062_extend_pesee_ticket_reference"),
    ]

    operations = [
        migrations.RunPython(repair_statuts, noop_reverse),
    ]
