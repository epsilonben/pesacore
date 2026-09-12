from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("weighing", "0060_add_date_heure_pesees"),
    ]

    operations = [
        migrations.CreateModel(
            name="PeseeSequence",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True,
                        primary_key=True,
                        serialize=False,
                        verbose_name="ID",
                    ),
                ),
                (
                    "sequence_type",
                    models.CharField(
                        choices=[
                            ("GENERAL", "Générale"),
                            ("YEARLY", "Annuelle"),
                            ("MONTHLY", "Mensuelle"),
                            ("DAILY", "Journalière"),
                        ],
                        max_length=20,
                        verbose_name="Type de séquence",
                    ),
                ),
                (
                    "period_key",
                    models.CharField(
                        help_text="GLOBAL, YYYY, YYYY-MM ou YYYY-MM-DD",
                        max_length=20,
                        verbose_name="Clé de période",
                    ),
                ),
                (
                    "last_value",
                    models.PositiveIntegerField(
                        default=0,
                        verbose_name="Dernière valeur",
                    ),
                ),
                (
                    "updated_at",
                    models.DateTimeField(auto_now=True),
                ),
            ],
            options={
                "verbose_name": "Séquence de pesée",
                "verbose_name_plural": "Séquences de pesée",
                "indexes": [
                    models.Index(
                        fields=["sequence_type", "period_key"],
                        name="weighing_pe_sequenc_period_idx",
                    ),
                ],
                "unique_together": {("sequence_type", "period_key")},
            },
        ),
        migrations.AddField(
            model_name="pesee",
            name="sequence_generale",
            field=models.PositiveIntegerField(
                blank=True,
                db_index=True,
                help_text="Numéro incrémental global de la pesée",
                null=True,
                verbose_name="Séquence générale",
            ),
        ),
        migrations.AddField(
            model_name="pesee",
            name="sequence_annuelle",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Numéro incrémental dans l'année (YYYY)",
                null=True,
                verbose_name="Séquence annuelle",
            ),
        ),
        migrations.AddField(
            model_name="pesee",
            name="sequence_mensuelle",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Numéro incrémental dans le mois (YYYY-MM)",
                null=True,
                verbose_name="Séquence mensuelle",
            ),
        ),
        migrations.AddField(
            model_name="pesee",
            name="sequence_journaliere",
            field=models.PositiveIntegerField(
                blank=True,
                help_text="Numéro incrémental dans la journée (YYYY-MM-DD)",
                null=True,
                verbose_name="Séquence journalière",
            ),
        ),
        migrations.AddIndex(
            model_name="pesee",
            index=models.Index(
                fields=["sequence_generale"],
                name="weighing_pe_seq_gen_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="pesee",
            index=models.Index(
                fields=["sequence_annuelle"],
                name="weighing_pe_seq_ann_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="pesee",
            index=models.Index(
                fields=["sequence_mensuelle"],
                name="weighing_pe_seq_men_idx",
            ),
        ),
        migrations.AddIndex(
            model_name="pesee",
            index=models.Index(
                fields=["sequence_journaliere"],
                name="weighing_pe_seq_jou_idx",
            ),
        ),
    ]
