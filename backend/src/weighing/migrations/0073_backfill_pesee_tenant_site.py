from django.db import migrations


def backfill_pesee_tenant_site(apps, schema_editor):
    Pesee = apps.get_model('weighing', 'Pesee')
    PontBascule = apps.get_model('pont_bascule', 'PontBascule')

    ponts = {
        str(pont.id): pont
        for pont in PontBascule.objects.all().only('id', 'site_id', 'tenant_id')
    }
    updates = []
    for pesee in Pesee.objects.filter(pont_bascule_id__isnull=False).only(
        'id', 'site_id', 'tenant_id', 'pont_bascule_id'
    ):
        pont = ponts.get(str(pesee.pont_bascule_id))
        if pont is None:
            continue
        changed = False
        if pesee.site_id is None and pont.site_id:
            pesee.site_id = pont.site_id
            changed = True
        if pesee.tenant_id is None and pont.tenant_id:
            pesee.tenant_id = pont.tenant_id
            changed = True
        if changed:
            updates.append(pesee)
        if len(updates) >= 500:
            Pesee.objects.bulk_update(updates, ['site', 'tenant'])
            updates = []
    if updates:
        Pesee.objects.bulk_update(updates, ['site', 'tenant'])


def noop_reverse(apps, schema_editor):
    return None


class Migration(migrations.Migration):
    dependencies = [
        ('weighing', '0072_align_weighing_models'),
        ('pont_bascule', '0009_rename_reference_field'),
    ]

    operations = [
        migrations.RunPython(backfill_pesee_tenant_site, noop_reverse),
    ]
