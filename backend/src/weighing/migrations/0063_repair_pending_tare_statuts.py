from django.db import migrations


def repair_statuts(apps, schema_editor):
    from ._repair_pending_v1 import repair_pending_statuts

    repair_pending_statuts(apps, schema_editor)


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):

    dependencies = [
        ("weighing", "0062_extend_pesee_ticket_reference"),
    ]

    operations = [
        migrations.RunPython(repair_statuts, noop_reverse),
    ]
