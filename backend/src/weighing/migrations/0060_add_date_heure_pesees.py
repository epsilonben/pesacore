from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("weighing", "0059_autocompletevalue_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="pesee",
            name="date_heure_premiere_pesee",
            field=models.DateTimeField(
                blank=True,
                help_text="Horodatage de la première pesée (chronologique)",
                null=True,
                verbose_name="Date/heure 1ère pesée",
            ),
        ),
        migrations.AddField(
            model_name="pesee",
            name="date_heure_deuxieme_pesee",
            field=models.DateTimeField(
                blank=True,
                help_text="Horodatage de la deuxième pesée (chronologique)",
                null=True,
                verbose_name="Date/heure 2ème pesée",
            ),
        ),
    ]
