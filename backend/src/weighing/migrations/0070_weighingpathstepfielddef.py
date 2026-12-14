from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0069_lots_traceability'),
    ]

    operations = [
        migrations.CreateModel(
            name='WeighingPathStepFieldDef',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('ordre', models.PositiveIntegerField(default=1)),
                ('code', models.CharField(max_length=50)),
                ('label', models.CharField(max_length=150)),
                ('field_type', models.CharField(
                    choices=[
                        ('TEXT', 'Texte'),
                        ('NUMBER', 'Nombre'),
                        ('TEXTAREA', 'Texte long'),
                        ('DATE', 'Date'),
                        ('BOOLEAN', 'Deux options (libellés libres)'),
                        ('SELECT', "Liste d'options"),
                        ('FILE', 'Fichier'),
                        ('REFERENCE', 'Référence métier'),
                    ],
                    default='TEXT',
                    max_length=20,
                )),
                ('obligatoire', models.BooleanField(default=False)),
                ('placeholder', models.CharField(blank=True, max_length=200)),
                ('help_text', models.CharField(blank=True, max_length=255)),
                ('config', models.JSONField(blank=True, default=dict)),
                ('default_value', models.CharField(blank=True, max_length=255)),
                ('is_active', models.BooleanField(default=True)),
                ('step', models.ForeignKey(
                    on_delete=django.db.models.deletion.CASCADE,
                    related_name='fields',
                    to='weighing.weighingpathstepdef',
                )),
            ],
            options={
                'ordering': ['ordre', 'id'],
                'unique_together': {('step', 'code')},
            },
        ),
    ]
