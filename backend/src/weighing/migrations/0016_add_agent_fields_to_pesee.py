# Generated manually on 2025-09-02 01:22

from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('weighing', '0015_merge_20250902_0003'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AddField(
            model_name='pesee',
            name='agent_premiere_pesee',
            field=models.ForeignKey(
                blank=True,
                help_text='Utilisateur qui a effectue la premiere pesee (brut)',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='pesees_premiere',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Agent premiere pesee'
            ),
        ),
        migrations.AddField(
            model_name='pesee',
            name='agent_deuxieme_pesee',
            field=models.ForeignKey(
                blank=True,
                help_text='Utilisateur qui a effectue la deuxieme pesee (tare)',
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='pesees_deuxieme',
                to=settings.AUTH_USER_MODEL,
                verbose_name='Agent deuxieme pesee'
            ),
        ),
    ]
