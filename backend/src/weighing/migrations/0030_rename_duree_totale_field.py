# Generated manually

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0029_allow_null_taille_field'),
    ]

    operations = [
        migrations.RenameField(
            model_name='pesee',
            old_name='durée_totale',
            new_name='duree_totale',
        ),
    ]
