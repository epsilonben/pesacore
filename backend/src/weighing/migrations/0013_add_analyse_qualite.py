# Generated manually for AnalyseQualite model

from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):
    dependencies = [
        ('weighing', '0012_add_magasin_convoyeur_to_pesee'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='AnalyseQualite',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('moisture', models.DecimalField(blank=True, decimal_places=2, help_text="Taux d'humidité en pourcentage", max_digits=5, null=True, verbose_name='Humidite (%)')),
                ('proteins', models.DecimalField(blank=True, decimal_places=2, help_text="Taux de proteines en pourcentage", max_digits=5, null=True, verbose_name='Proteines (%)')),
                ('hectoliter_weight', models.DecimalField(blank=True, decimal_places=2, help_text='Poids par hectolitre', max_digits=6, null=True, verbose_name='Poids hectolitre (kg/hl)')),
                ('impurities', models.DecimalField(blank=True, decimal_places=2, help_text="Taux d'impuretés en pourcentage", max_digits=5, null=True, verbose_name='Impuretes (%)')),
                ('broken_grains', models.DecimalField(blank=True, decimal_places=2, help_text="Taux de grains casses en pourcentage", max_digits=5, null=True, verbose_name='Grains casses (%)')),
                ('germinated_grains', models.DecimalField(blank=True, decimal_places=2, help_text="Taux de grains germes en pourcentage", max_digits=5, null=True, verbose_name='Grains germes (%)')),
                ('quality_decision', models.CharField(blank=True, choices=[('ACCEPTE', 'Accepte'), ('ACCEPTE_RESERVE', 'Accepte avec reserve'), ('REFUSE', 'Refuse')], help_text='Decision finale sur la qualite', max_length=20, null=True, verbose_name='Decision qualite')),
                ('quality_score', models.DecimalField(blank=True, decimal_places=2, help_text='Score de qualite calcule automatiquement', max_digits=5, null=True, verbose_name='Score qualite')),
                ('observations', models.TextField(blank=True, help_text='Observations sur la qualite du produit', verbose_name='Observations')),
                ('analysed_at', models.DateTimeField(auto_now_add=True, help_text='Date et heure de l\'analyse', verbose_name='Analysé le')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('analysed_by', models.ForeignKey(blank=True, help_text="Utilisateur qui a effectué l'analyse", null=True, on_delete=django.db.models.deletion.SET_NULL, to=settings.AUTH_USER_MODEL, verbose_name='Analyse par')),
                ('pesee', models.OneToOneField(help_text='Pesee associee a cette analyse', on_delete=django.db.models.deletion.CASCADE, related_name='analyse_qualite', to='weighing.pesee', verbose_name='Pesee')),
            ],
            options={
                'verbose_name': 'Analyse qualite',
                'verbose_name_plural': 'Analyses qualite',
                'ordering': ['-analysed_at'],
            },
        ),
        migrations.AddIndex(
            model_name='analysequalite',
            index=models.Index(fields=['pesee'], name='weighing_an_pesee_id_12345678_idx'),
        ),
        migrations.AddIndex(
            model_name='analysequalite',
            index=models.Index(fields=['quality_decision'], name='weighing_an_quality_12345678_idx'),
        ),
        migrations.AddIndex(
            model_name='analysequalite',
            index=models.Index(fields=['analysed_at'], name='weighing_an_analysed_12345678_idx'),
        ),
    ]
