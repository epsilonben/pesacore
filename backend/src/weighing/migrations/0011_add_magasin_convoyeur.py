# Generated manually

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0010_auto_20250831_2204'),
        ('sitesmgmt', '0001_initial'),
    ]

    operations = [
        migrations.CreateModel(
            name='Magasin',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nom', models.CharField(max_length=100, verbose_name='Nom du magasin')),
                ('code', models.CharField(max_length=20, unique=True, verbose_name='Code du magasin')),
                ('type_magasin', models.CharField(choices=[('DEPOT', 'Depot'), ('MAGASIN', 'Magasin'), ('ENTREPOT', 'Entrepot'), ('SILO', 'Silo'), ('HANGAR', 'Hangar'), ('PLATEFORME', 'Plateforme')], default='MAGASIN', max_length=50, verbose_name='Type')),
                ('adresse', models.TextField(verbose_name='Adresse')),
                ('ville', models.CharField(max_length=100, verbose_name='Ville')),
                ('region', models.CharField(blank=True, max_length=100, verbose_name='Region')),
                ('pays', models.CharField(default="Côte d'Ivoire", max_length=100, verbose_name='Pays')),
                ('code_postal', models.CharField(blank=True, max_length=10, verbose_name='Code postal')),
                ('latitude', models.DecimalField(blank=True, decimal_places=7, max_digits=10, null=True, verbose_name='Latitude')),
                ('longitude', models.DecimalField(blank=True, decimal_places=7, max_digits=10, null=True, verbose_name='Longitude')),
                ('capacite_maximale', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, verbose_name='Capacite max (t)')),
                ('surface', models.DecimalField(blank=True, decimal_places=2, max_digits=10, null=True, verbose_name='Surface (m²)')),
                ('hauteur', models.DecimalField(blank=True, decimal_places=2, max_digits=5, null=True, verbose_name='Hauteur (m)')),
                ('equipements', models.TextField(blank=True, verbose_name='Equipements')),
                ('installations', models.TextField(blank=True, verbose_name='Installations')),
                ('responsable_nom', models.CharField(blank=True, max_length=100, verbose_name='Responsable')),
                ('responsable_telephone', models.CharField(blank=True, max_length=20, verbose_name='Tel responsable')),
                ('responsable_email', models.EmailField(blank=True, max_length=254, verbose_name='Email responsable')),
                ('statut', models.CharField(choices=[('ACTIF', 'Actif'), ('INACTIF', 'Inactif'), ('MAINTENANCE', 'Maintenance'), ('FERME', 'Ferme')], default='ACTIF', max_length=20, verbose_name='Statut')),
                ('est_operational', models.BooleanField(default=True, verbose_name='Operationnel')),
                ('horaires_ouverture', models.TextField(blank=True, verbose_name='Horaires')),
                ('notes', models.TextField(blank=True, verbose_name='Notes')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('site', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, to='sitesmgmt.site', verbose_name='Site')),
            ],
            options={
                'verbose_name': 'Magasin',
                'verbose_name_plural': 'Magasins',
                'ordering': ['nom'],
            },
        ),
        migrations.CreateModel(
            name='Convoyeur',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('nom', models.CharField(max_length=100, verbose_name='Nom')),
                ('prenom', models.CharField(max_length=100, verbose_name='Prenom')),
                ('nom_complet', models.CharField(blank=True, max_length=200, verbose_name='Nom complet')),
                ('numero_identification', models.CharField(max_length=50, unique=True, verbose_name='N° identification')),
                ('type_identification', models.CharField(choices=[('CNI', 'CNI'), ('PASSEPORT', 'Passeport'), ('PERMIS', 'Permis'), ('BADGE', 'Badge'), ('AUTRE', 'Autre')], default='CNI', max_length=20, verbose_name='Type ID')),
                ('telephone', models.CharField(max_length=20, verbose_name='Telephone')),
                ('telephone_secondaire', models.CharField(blank=True, max_length=20, verbose_name='Tel secondaire')),
                ('email', models.EmailField(blank=True, max_length=254, verbose_name='Email')),
                ('adresse', models.TextField(blank=True, verbose_name='Adresse')),
                ('ville', models.CharField(blank=True, max_length=100, verbose_name='Ville')),
                ('entreprise', models.CharField(blank=True, max_length=200, verbose_name='Entreprise')),
                ('fonction', models.CharField(blank=True, max_length=100, verbose_name='Fonction')),
                ('numero_badge', models.CharField(blank=True, max_length=50, verbose_name='N° badge')),
                ('statut', models.CharField(choices=[('ACTIF', 'Actif'), ('INACTIF', 'Inactif'), ('SUSPENDU', 'Suspendu'), ('BLOQUE', 'Bloque')], default='ACTIF', max_length=20, verbose_name='Statut')),
                ('est_autorise', models.BooleanField(default=True, verbose_name='Autorise')),
                ('niveau_acces', models.CharField(choices=[('BASIC', 'Basique'), ('STANDARD', 'Standard'), ('ELEVE', 'Eleve'), ('ADMIN', 'Admin')], default='STANDARD', max_length=20, verbose_name='Niveau acces')),
                ('zones_autorisees', models.TextField(blank=True, verbose_name='Zones autorisees')),
                ('certifications', models.TextField(blank=True, verbose_name='Certifications')),
                ('formations', models.TextField(blank=True, verbose_name='Formations')),
                ('date_derniere_formation', models.DateField(blank=True, null=True, verbose_name='Derniere formation')),
                ('nombre_accompagnements', models.PositiveIntegerField(default=0, verbose_name='Nbr accompagnements')),
                ('date_dernier_accompagnement', models.DateTimeField(blank=True, null=True, verbose_name='Dernier accompagnement')),
                ('notes', models.TextField(blank=True, verbose_name='Notes')),
                ('observations_securite', models.TextField(blank=True, verbose_name='Obs securite')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('camion_attache', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='weighing.camion', verbose_name='Camion attache')),
            ],
            options={
                'verbose_name': 'Convoyeur',
                'verbose_name_plural': 'Convoyeurs',
                'ordering': ['nom', 'prenom'],
            },
        ),
        migrations.AddIndex(
            model_name='magasin',
            index=models.Index(fields=['nom'], name='weighing_ma_nom_fc80d5_idx'),
        ),
        migrations.AddIndex(
            model_name='magasin',
            index=models.Index(fields=['code'], name='weighing_ma_code_036502_idx'),
        ),
        migrations.AddIndex(
            model_name='magasin',
            index=models.Index(fields=['type_magasin'], name='weighing_ma_type_ma_15c4e3_idx'),
        ),
        migrations.AddIndex(
            model_name='magasin',
            index=models.Index(fields=['statut'], name='weighing_ma_statut_dd68ca_idx'),
        ),
        migrations.AddIndex(
            model_name='magasin',
            index=models.Index(fields=['site'], name='weighing_ma_site_id_546c8b_idx'),
        ),
        migrations.AddIndex(
            model_name='convoyeur',
            index=models.Index(fields=['nom', 'prenom'], name='weighing_co_nom_ec9a80_idx'),
        ),
        migrations.AddIndex(
            model_name='convoyeur',
            index=models.Index(fields=['numero_identification'], name='weighing_co_numero__20a11d_idx'),
        ),
        migrations.AddIndex(
            model_name='convoyeur',
            index=models.Index(fields=['statut'], name='weighing_co_statut_2bd42f_idx'),
        ),
        migrations.AddIndex(
            model_name='convoyeur',
            index=models.Index(fields=['camion_attache'], name='weighing_co_camion__00fdaf_idx'),
        ),
        migrations.AddIndex(
            model_name='convoyeur',
            index=models.Index(fields=['entreprise'], name='weighing_co_entrepr_308b55_idx'),
        ),
        migrations.AddField(
            model_name='magasin',
            name='produits_acceptes',
            field=models.ManyToManyField(blank=True, to='weighing.produit', verbose_name='Produits acceptes'),
        ),
    ]
