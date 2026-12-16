"""
Signaux pour l'application platform.
"""
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from django.contrib.auth.models import Group

from .models import PlatformRole


@receiver(post_save, sender=PlatformRole)
def create_platform_role_group(sender, instance, created, **kwargs):
    """
    Créer automatiquement un groupe Django pour chaque rôle de plateforme.
    """
    if created:
        group_name = f"platform_{instance.name.lower()}"
        Group.objects.get_or_create(name=group_name)
        print(f"✅ Groupe Django créé: {group_name}")


@receiver(pre_save, sender=PlatformRole)
def validate_platform_role(sender, instance, **kwargs):
    """
    Valider les données du rôle de plateforme avant sauvegarde.
    """
    # Hiérarchie documentée: plateforme 0-2, tenant 3-5, site 6-8, opérationnel 9-11.
    allowed_levels = {
        'PLATFORM': range(0, 3),
        'TENANT': range(3, 6),
        'SITE': range(6, 9),
        'OPERATIONAL': range(9, 12),
    }
    allowed = allowed_levels.get(instance.role_type)
    if allowed is not None and instance.level not in allowed:
        raise ValueError(
            f"Niveau {instance.level} incompatible avec le type de rôle {instance.role_type}"
        )
