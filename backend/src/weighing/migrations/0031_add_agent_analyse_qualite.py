# Generated manually

from django.db import migrations, models
import django.db.models.deletion
from django.conf import settings


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0030_rename_duree_totale_field'),
    ]

    operations = [
        migrations.AddField(
            model_name='pesee',
            name='agent_analyse_qualite',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='pesees_analyse_qualite',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Agent analyse qualite',
                help_text='Utilisateur qui a effectue l\'analyse qualite'
            ),
        ),
    ]
