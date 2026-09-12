# Generated manually to fix user model reference

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('sitesmgmt', '0001_initial'),
        ('accounts', '0001_initial'),  # Dependance sur l'app accounts
    ]

    operations = [
        migrations.CreateModel(
            name='Tenant',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(help_text="Nom de l'organisation ou entreprise", max_length=100, verbose_name='Nom du tenant')),
                ('code', models.CharField(help_text="Code unique du tenant (ex: PESACORE, CLIENT01)", max_length=20, unique=True, verbose_name='Code tenant')),
                ('is_active', models.BooleanField(default=True, help_text="Indique si le tenant est actif", verbose_name='Actif')),
                ('created_at', models.DateTimeField(auto_now_add=True, verbose_name='Cree le')),
                ('updated_at', models.DateTimeField(auto_now=True, verbose_name='Mis a jour le')),
            ],
            options={
                'verbose_name': 'Tenant',
                'verbose_name_plural': 'Tenants',
                'ordering': ['name'],
            },
        ),
        migrations.CreateModel(
            name='SiteSwitchLog',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('timestamp', models.DateTimeField(auto_now_add=True, verbose_name='Horodatage')),
                ('ip_address', models.GenericIPAddressField(blank=True, null=True, verbose_name='Adresse IP')),
                ('user_agent', models.TextField(blank=True, verbose_name='User Agent')),
                ('from_site', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='switches_from', to='sitesmgmt.site', verbose_name='Site de depart')),
                ('to_site', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='switches_to', to='sitesmgmt.site', verbose_name='Site de destination')),
                ('user', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='site_switches', to='accounts.user', verbose_name='Utilisateur')),
            ],
            options={
                'verbose_name': 'Log de changement de site',
                'verbose_name_plural': 'Logs de changement de site',
                'ordering': ['-timestamp'],
            },
        ),
        migrations.AddField(
            model_name='site',
            name='params_pont',
            field=models.JSONField(blank=True, default=dict, help_text='Parametres specifiques aux ponts bascules du site', verbose_name='Parametres pont bascule'),
        ),
        migrations.AddField(
            model_name='site',
            name='params_reseau',
            field=models.JSONField(blank=True, default=dict, help_text='Parametres reseau du site', verbose_name='Parametres reseau'),
        ),
        migrations.AddField(
            model_name='site',
            name='site_type',
            field=models.CharField(choices=[('STANDARD', 'Site standard'), ('INDUSTRIAL', 'Site industriel'), ('MOBILE', 'Site mobile'), ('WAREHOUSE', 'Entrepot')], default='STANDARD', help_text='Type de site', max_length=20, verbose_name='Type de site'),
        ),
        migrations.AddField(
            model_name='site',
            name='tenant',
            field=models.ForeignKey(default=1, help_text='Tenant proprietaire du site', on_delete=django.db.models.deletion.CASCADE, related_name='sites', to='sitesmgmt.tenant', verbose_name='Tenant'),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name='usersite',
            name='is_default',
            field=models.BooleanField(default=False, help_text="Indique si c'est le site par defaut pour l'utilisateur", verbose_name='Site par defaut'),
        ),
        # Creer les index avec des noms uniques
        migrations.RunSQL(
            sql="""
            CREATE INDEX IF NOT EXISTS sitesmgmt_site_tenant_is_active_idx 
            ON sitesmgmt_site (tenant_id, is_active);
            
            CREATE INDEX IF NOT EXISTS sitesmgmt_site_code_idx 
            ON sitesmgmt_site (code);
            
            CREATE INDEX IF NOT EXISTS sitesmgmt_usersite_user_is_active_idx 
            ON sitesmgmt_usersite (user_id, is_active);
            
            CREATE INDEX IF NOT EXISTS sitesmgmt_usersite_user_is_default_idx 
            ON sitesmgmt_usersite (user_id, is_default);
            
            CREATE INDEX IF NOT EXISTS sitesmgmt_siteswitchlog_user_timestamp_idx 
            ON sitesmgmt_siteswitchlog (user_id, timestamp);
            
            CREATE INDEX IF NOT EXISTS sitesmgmt_siteswitchlog_timestamp_idx 
            ON sitesmgmt_siteswitchlog (timestamp);
            """,
            reverse_sql="""
            DROP INDEX IF EXISTS sitesmgmt_site_tenant_is_active_idx;
            DROP INDEX IF EXISTS sitesmgmt_site_code_idx;
            DROP INDEX IF EXISTS sitesmgmt_usersite_user_is_active_idx;
            DROP INDEX IF EXISTS sitesmgmt_usersite_user_is_default_idx;
            DROP INDEX IF EXISTS sitesmgmt_siteswitchlog_user_timestamp_idx;
            DROP INDEX IF EXISTS sitesmgmt_siteswitchlog_timestamp_idx;
            """
        ),
    ]
