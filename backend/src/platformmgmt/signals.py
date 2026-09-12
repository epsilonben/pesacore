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
    # Vérifier que le niveau est cohérent avec le type de rôle
    if instance.role_type == 'PLATFORM' and instance.level > 2:
        raise ValueError("Les rôles de plateforme ne peuvent pas avoir un niveau supérieur à 2")
    
    if instance.role_type == 'TENANT' and instance.level > 2:
        raise ValueError("Les rôles de tenant ne peuvent pas avoir un niveau supérieur à 2")
    
    if instance.role_type == 'SITE' and instance.level > 2:
        raise ValueError("Les rôles de site ne peuvent pas avoir un niveau supérieur à 2")
    
    if instance.role_type == 'OPERATIONAL' and instance.level > 2:
        raise ValueError("Les rôles opérationnels ne peuvent pas avoir un niveau supérieur à 2")
