from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import TwoFactorAuth, LoginAttempt

User = get_user_model()


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(max_length=128, write_only=True)


class TwoFactorSetupSerializer(serializers.Serializer):
    type = serializers.ChoiceField(choices=[
        ('email', 'Email'),
        ('totp', 'TOTP (Google Authenticator)')
    ])


class TwoFactorVerifySerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    code = serializers.CharField(max_length=6, min_length=6)


class EmailVerificationSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()


class BackupCodeSerializer(serializers.Serializer):
    backup_code = serializers.CharField(max_length=8, min_length=8)


class TwoFactorAuthSerializer(serializers.ModelSerializer):
    class Meta:
        model = TwoFactorAuth
        fields = ['is_enabled', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class LoginAttemptSerializer(serializers.ModelSerializer):
    """Serializer pour l'historique des tentatives de connexion."""

    class Meta:
        model = LoginAttempt
        fields = [
            'id', 'ip_address', 'user_agent', 'success',
            'two_factor_required', 'two_factor_success', 'created_at',
        ]
        read_only_fields = fields


class UserProfileSerializer(serializers.ModelSerializer):
    two_factor_status = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'two_factor_status']
        read_only_fields = ['id']
    
    def get_two_factor_status(self, obj) -> dict:
        try:
            two_factor = obj.two_factor_auth
            return {
                'is_enabled': two_factor.is_enabled,
                'has_backup_codes': len(two_factor.backup_codes) > 0,
                'backup_codes_count': len(two_factor.backup_codes)
            }
        except TwoFactorAuth.DoesNotExist:
            return {
                'is_enabled': False,
                'has_backup_codes': False,
                'backup_codes_count': 0
            }
