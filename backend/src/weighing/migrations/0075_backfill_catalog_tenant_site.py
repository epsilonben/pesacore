from django.db import migrations


CATALOG_FROM_PESEE = (
    ('client_id', 'Client'),
    ('exportateur_id', 'Exportateur'),
    ('transporteur_id', 'Transporteur'),
    ('remorque_id', 'Remorque'),
    ('convoyeur_id', 'Convoyeur'),
    ('conditionnement_id', 'Conditionnement'),
    ('fiche_id', 'Fiche'),
)


def _stamp(obj, tenant_id, site_id):
    if tenant_id is None and site_id is None:
        return False
    if obj.tenant_id is None and obj.site_id is None:
        obj.tenant_id = tenant_id
        obj.site_id = site_id
        return True
    if tenant_id and obj.tenant_id and obj.tenant_id != tenant_id:
        # Catalogue historiquement partagé entre entreprises : rester non tamponné.
        obj.tenant_id = None
        obj.site_id = None
        return True
    changed = False
    if obj.tenant_id is None and tenant_id:
        obj.tenant_id = tenant_id
        changed = True
    if obj.site_id is None and site_id:
        obj.site_id = site_id
        changed = True
    return changed


def backfill_catalog_tenant_site(apps, schema_editor):
    Pesee = apps.get_model('weighing', 'Pesee')
    models = {
        name: apps.get_model('weighing', name)
        for _, name in CATALOG_FROM_PESEE
    }
    cache = {name: {} for name in models}

    for pesee in Pesee.objects.all().only(
        'id',
        'tenant_id',
        'site_id',
        'client_id',
        'exportateur_id',
        'transporteur_id',
        'remorque_id',
        'convoyeur_id',
        'conditionnement_id',
        'fiche_id',
    ):
        for field, model_name in CATALOG_FROM_PESEE:
            pk = getattr(pesee, field)
            if not pk:
                continue
            obj = cache[model_name].get(pk)
            if obj is None:
                obj = models[model_name].objects.filter(pk=pk).first()
                if obj is None:
                    continue
                cache[model_name][pk] = obj
            _stamp(obj, pesee.tenant_id, pesee.site_id)

    Remorque = models['Remorque']
    Camion = apps.get_model('weighing', 'Camion')
    for remorque in Remorque.objects.filter(camion_associe_id__isnull=False):
        camion = Camion.objects.filter(pk=remorque.camion_associe_id).first()
        if camion:
            _stamp(remorque, camion.tenant_id, camion.site_id)
            cache['Remorque'][remorque.pk] = remorque

    Convoyeur = models['Convoyeur']
    for convoyeur in Convoyeur.objects.filter(camion_attache_id__isnull=False):
        camion = Camion.objects.filter(pk=convoyeur.camion_attache_id).first()
        if camion:
            _stamp(convoyeur, camion.tenant_id, camion.site_id)
            cache['Convoyeur'][convoyeur.pk] = convoyeur

    Produit = apps.get_model('weighing', 'Produit')
    Conditionnement = models['Conditionnement']
    for produit in Produit.objects.filter(conditionnement_id__isnull=False):
        conditionnement = cache['Conditionnement'].get(produit.conditionnement_id)
        if conditionnement is None:
            conditionnement = Conditionnement.objects.filter(pk=produit.conditionnement_id).first()
            if conditionnement is None:
                continue
            cache['Conditionnement'][conditionnement.pk] = conditionnement
        _stamp(conditionnement, produit.tenant_id, produit.site_id)

    for model_name, objects in cache.items():
        rows = list(objects.values())
        if rows:
            models[model_name].objects.bulk_update(rows, ['tenant', 'site'])


def noop_reverse(apps, schema_editor):
    return None


class Migration(migrations.Migration):
    dependencies = [
        ('weighing', '0074_catalog_tenant_site'),
    ]

    operations = [
        migrations.RunPython(backfill_catalog_tenant_site, noop_reverse),
    ]
