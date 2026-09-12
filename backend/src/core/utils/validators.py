"""
Custom validators for Pesacore API.
"""
import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _


def validate_phone_number(value):
    """
    Validate phone number format (Côte d'Ivoire).
    """
    # Remove spaces and special characters
    cleaned = re.sub(r'[\s\-\(\)]', '', str(value))
    
    # Check if it's a valid Côte d'Ivoire phone number
    # Format: +225 + 8 chiffres (fixe) OU +225 + 10 chiffres (mobile)
    # OU 225 + 8 chiffres (fixe) OU 225 + 10 chiffres (mobile)
    # OU 8 chiffres (fixe) OU 10 chiffres (mobile)
    if not re.match(r'^(\+225|225)?([0-9]{8}|[0-9]{10})$', cleaned):
        raise ValidationError(
            _('%(value)s n\'est pas un numéro de téléphone valide pour la Côte d\'Ivoire.'),
            params={'value': value},
        )
    
    return cleaned


def validate_plate_number(value):
    """
    Validate vehicle plate number format (Côte d'Ivoire).
    """
    # Remove spaces
    cleaned = str(value).upper().replace(' ', '')
    
    # Check if it's a valid Côte d'Ivoire plate number
    if not re.match(r'^[0-9]{2}[A-Z]{2}[0-9]{3}[A-Z]{2}$', cleaned):
        raise ValidationError(
            _('%(value)s n\'est pas un numéro de plaque valide pour la Côte d\'Ivoire.'),
            params={'value': value},
        )
    
    return cleaned


def validate_weight(value):
    """
    Validate weight value (positive number).
    """
    if value <= 0:
        raise ValidationError(
            _('Le poids doit être un nombre positif.'),
            params={'value': value},
        )
    
    # Suppression de la restriction de 100 tonnes
    # if value > 100000:  # 100 tons max
    #     raise ValidationError(
    #         _('Le poids ne peut pas dépasser 100 tonnes.'),
    #         params={'value': value},
    #     )
    
    return value


def validate_reference(value):
    """
    Validate reference format (alphanumeric with optional hyphens).
    """
    if not re.match(r'^[A-Z0-9\-]{3,40}$', str(value).upper()):
        raise ValidationError(
            _('%(value)s n\'est pas une référence valide. Utilisez des lettres, chiffres et tirets (3-40 caractères).'),
            params={'value': value},
        )
    
    return str(value).upper()


def validate_cooperative_name(value):
    """
    Validate cooperative name format.
    """
    if len(str(value).strip()) < 2:
        raise ValidationError(
            _('Le nom de la coopérative doit contenir au moins 2 caractères.'),
            params={'value': value},
        )
    
    if len(str(value).strip()) > 100:
        raise ValidationError(
            _('Le nom de la coopérative ne peut pas dépasser 100 caractères.'),
            params={'value': value},
        )
    
    return str(value).strip()
