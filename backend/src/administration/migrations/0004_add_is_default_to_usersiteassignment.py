# Generated manually for adding is_default field to UserSiteAssignment

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('administration', '0003_migrate_usersite_data'),
    ]

    operations = [
        migrations.AddField(
            model_name='usersiteassignment',
            name='is_default',
            field=models.BooleanField(
                default=False,
                help_text='Indique si c\'est le site par défaut pour l\'utilisateur'
            ),
        ),
        migrations.AddIndex(
            model_name='usersiteassignment',
            index=models.Index(fields=['user', 'is_default'], name='user_site_assignments_user_is_default_idx'),
        ),
    ]
