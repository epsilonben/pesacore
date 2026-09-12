from django.db import migrations, models
import core.utils.validators


class Migration(migrations.Migration):

    dependencies = [
        ("weighing", "0061_add_pesee_sequences"),
    ]

    operations = [
        migrations.AlterField(
            model_name="pesee",
            name="reference",
            field=models.CharField(
                help_text="Reference unique de la pesee (PES-AAMMJJ-HHMM-RR-seq)",
                max_length=40,
                unique=True,
                validators=[core.utils.validators.validate_reference],
                verbose_name="Reference",
            ),
        ),
        migrations.AlterField(
            model_name="ticket",
            name="reference",
            field=models.CharField(
                default="TICKET-001",
                help_text="Reference unique du ticket",
                max_length=40,
                unique=True,
                validators=[core.utils.validators.validate_reference],
                verbose_name="Reference",
            ),
        ),
    ]
