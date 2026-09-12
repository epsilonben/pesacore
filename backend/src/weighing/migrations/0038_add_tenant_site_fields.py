# Generated manually for multi-tenant support

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('sitesmgmt', '0001_initial'),
        ('weighing', '0037_add_product_code_step1'),
    ]

    operations = [
        # Ajouter tenant et site à Pesee
        migrations.AddField(
            model_name='pesee',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='pesees',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='pesee',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='pesees',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Produit
        migrations.AddField(
            model_name='produit',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='produits',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='produit',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='produits',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Camion
        migrations.AddField(
            model_name='camion',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='camions',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='camion',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='camions',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Chauffeur
        migrations.AddField(
            model_name='chauffeur',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='chauffeurs',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='chauffeur',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='chauffeurs',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Fournisseur
        migrations.AddField(
            model_name='fournisseur',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='fournisseurs',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='fournisseur',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='fournisseurs',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Client
        migrations.AddField(
            model_name='client',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='clients',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='client',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='clients',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Exportateur
        migrations.AddField(
            model_name='exportateur',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='exportateurs',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='exportateur',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='exportateurs',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Transporteur
        migrations.AddField(
            model_name='transporteur',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='transporteurs',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='transporteur',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='transporteurs',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Remorque
        migrations.AddField(
            model_name='remorque',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='remorques',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='remorque',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='remorques',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Ajouter tenant et site à Conditionnement
        migrations.AddField(
            model_name='conditionnement',
            name='tenant',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='conditionnements',
                to='sitesmgmt.tenant',
                verbose_name='Tenant'
            ),
        ),
        migrations.AddField(
            model_name='conditionnement',
            name='site',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name='conditionnements',
                to='sitesmgmt.site',
                verbose_name='Site'
            ),
        ),
        
        # Index pour performance (sans CONCURRENTLY pour éviter l'erreur de transaction)
        migrations.RunSQL(
            "CREATE INDEX IF NOT EXISTS idx_pesee_tenant_site ON weighing_pesée(tenant_id, site_id);",
            reverse_sql="DROP INDEX IF EXISTS idx_pesee_tenant_site;"
        ),
        migrations.RunSQL(
            "CREATE INDEX IF NOT EXISTS idx_produit_tenant_site ON weighing_produit(tenant_id, site_id);",
            reverse_sql="DROP INDEX IF EXISTS idx_produit_tenant_site;"
        ),
        migrations.RunSQL(
            "CREATE INDEX IF NOT EXISTS idx_camion_tenant_site ON weighing_camion(tenant_id, site_id);",
            reverse_sql="DROP INDEX IF EXISTS idx_camion_tenant_site;"
        ),
    ]

