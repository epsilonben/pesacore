from rest_framework import serializers
from .models import PbSettings


class PbSettingsSerializer(serializers.ModelSerializer):
    """Serializer pour les paramètres de la plateforme."""
    
    class Meta:
        model = PbSettings
        fields = ['id', 'setting_name', 'setting_value', 'autoload', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def to_representation(self, instance):
        """Retourne la valeur décodée en JSON."""
        data = super().to_representation(instance)
        data['setting_value'] = instance.get_json_value()
        return data


class MotifRefoulementSerializer(serializers.Serializer):
    """Serializer pour les motifs de refoulement."""
    id = serializers.CharField(max_length=100)
    libelle = serializers.CharField(max_length=255)
    description = serializers.CharField()
    categorie = serializers.CharField(max_length=100)
    criticite = serializers.ChoiceField(choices=[
        ('Critique', 'Critique'),
        ('Haute', 'Haute'),
        ('Moyenne', 'Moyenne'),
        ('Faible', 'Faible')
    ])
    code = serializers.CharField(max_length=10)