from django.db import models
from django.core.validators import MinLengthValidator


class PbSettings(models.Model):
    """
    Modele pour stocker les parametres de la plateforme
    Structure similaire a wp_options de WordPress
    """
    id = models.AutoField(primary_key=True)
    setting_name = models.CharField(
        max_length=255,
        unique=True,
        validators=[MinLengthValidator(1)],
        help_text="Nom de l'option (clé unique)"
    )
    setting_value = models.TextField(
        help_text="Valeur de l'option (JSON stringifié)"
    )
    autoload = models.BooleanField(
        default=True,
        help_text="Détermine si l'option doit être chargée automatiquement"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'pb_settings'
        verbose_name = 'Parametre'
        verbose_name_plural = 'Parametres'
        ordering = ['setting_name']

    def __str__(self):
        return f"{self.setting_name}: {self.setting_value[:50]}..."

    def get_json_value(self):
        """
        Retourne la valeur decodee en JSON
        """
        import json
        try:
            return json.loads(self.setting_value)
        except (json.JSONDecodeError, TypeError):
            return self.setting_value

    def set_json_value(self, value):
        """
        Encode la valeur en JSON et la stocke
        """
        import json
        if isinstance(value, str):
            # Si c'est deja une string, on la stocke telle quelle
            self.setting_value = value
        else:
            # Sinon on l'encode en JSON
            self.setting_value = json.dumps(value, ensure_ascii=False, indent=2)

    @classmethod
    def get_setting(cls, name, default=None):
        """
        Recupere une option par son nom
        """
        try:
            setting = cls.objects.get(setting_name=name)
            return setting.get_json_value()
        except cls.DoesNotExist:
            return default

    @classmethod
    def set_setting(cls, name, value, autoload=True):
        """
        Definit une option
        """
        setting, created = cls.objects.get_or_create(
            setting_name=name,
            defaults={'autoload': autoload}
        )
        setting.set_json_value(value)
        setting.autoload = autoload
        setting.save()
        return setting

    @classmethod
    def delete_setting(cls, name):
        """
        Supprime une option
        """
        try:
            setting = cls.objects.get(setting_name=name)
            setting.delete()
            return True
        except cls.DoesNotExist:
            return False
