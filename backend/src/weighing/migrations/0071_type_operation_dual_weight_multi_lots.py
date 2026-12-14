from decimal import Decimal

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0070_weighingpathstepfielddef'),
    ]

    operations = [
        migrations.AddField(
            model_name='lot',
            name='type_operation',
            field=models.CharField(
                choices=[
                    ('RECEPTION', 'Réception'),
                    ('TRANSFERT', 'Transfert'),
                    ('EXPEDITION', 'Expédition'),
                    ('VENTE', 'Vente'),
                    ('EXPORT', 'Export'),
                ],
                db_index=True,
                default='RECEPTION',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='weighingpathdefinition',
            name='type_operation',
            field=models.CharField(
                choices=[
                    ('RECEPTION', 'Réception'),
                    ('TRANSFERT', 'Transfert'),
                    ('EXPEDITION', 'Expédition'),
                    ('VENTE', 'Vente'),
                    ('EXPORT', 'Export'),
                ],
                db_index=True,
                default='RECEPTION',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='lotpathrun',
            name='poids_net_final_kg',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True),
        ),
        migrations.AddField(
            model_name='lotpathsteprun',
            name='ordre_pesee',
            field=models.CharField(
                blank=True,
                choices=[
                    ('TARE_PUIS_BRUT', 'Tare puis brut'),
                    ('BRUT_PUIS_TARE', 'Brut puis tare'),
                ],
                default='',
                max_length=20,
            ),
        ),
        migrations.AddField(
            model_name='lotpathsteprun',
            name='poids_brut_kg',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True),
        ),
        migrations.AddField(
            model_name='lotpathsteprun',
            name='poids_net_kg',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True),
        ),
        migrations.AddField(
            model_name='lotpathsteprun',
            name='poids_tare_kg',
            field=models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True),
        ),
        migrations.CreateModel(
            name='LotPathRunLot',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ordre', models.PositiveIntegerField(default=1)),
                ('quantite_declaree_kg', models.DecimalField(blank=True, decimal_places=2, max_digits=14, null=True)),
                ('lot', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='path_run_links',
                    to='weighing.lot',
                )),
                ('run', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='run_lots',
                    to='weighing.lotpathrun',
                )),
            ],
            options={
                'ordering': ['ordre', 'id'],
            },
        ),
        migrations.AddConstraint(
            model_name='lotpathrunlot',
            constraint=models.UniqueConstraint(fields=('run', 'lot'), name='uniq_path_run_lot'),
        ),
    ]
