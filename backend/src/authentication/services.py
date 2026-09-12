import pyotp
import secrets
import string
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .models import TwoFactorAuth, EmailVerificationCode, LoginAttempt


class TwoFactorService:
    """Service pour la gestion de l'authentification à deux facteurs"""
    
    @staticmethod
    def generate_totp_secret():
        """Génère une clé secrète TOTP"""
        return pyotp.random_base32()
    
    @staticmethod
    def generate_totp_uri(secret, username, issuer="Pont Bascule"):
        """Génère l'URI TOTP pour les applications d'authentification"""
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(name=username, issuer_name=issuer)
    
    @staticmethod
    def verify_totp_code(secret, code):
        """Vérifie un code TOTP"""
        totp = pyotp.TOTP(secret)
        return totp.verify(code, valid_window=1)  # Tolérance de 30 secondes
    
    @staticmethod
    def generate_backup_codes(count=8):
        """Génère des codes de sauvegarde"""
        codes = []
        for _ in range(count):
            code = ''.join(secrets.choice(string.digits) for _ in range(8))
            codes.append(code)
        return codes


class EmailVerificationService:
    """Service pour la vérification par email"""
    
    @staticmethod
    def generate_verification_code():
        """Génère un code de vérification à 6 chiffres"""
        return ''.join(secrets.choice(string.digits) for _ in range(6))
    
    @staticmethod
    def create_verification_code(user, email):
        """Crée un nouveau code de vérification"""
        # Supprime les anciens codes non utilisés
        EmailVerificationCode.objects.filter(
            user=user, 
            email=email, 
            is_used=False
        ).delete()
        
        # Crée un nouveau code
        code = EmailVerificationService.generate_verification_code()
        expires_at = timezone.now() + timedelta(minutes=15)  # Expire dans 15 minutes
        
        verification_code = EmailVerificationCode.objects.create(
            user=user,
            code=code,
            email=email,
            expires_at=expires_at
        )
        
        return verification_code
    
    @staticmethod
    def send_verification_email(user, code, email):
        """Envoie l'email de vérification"""
        subject = "Code de vérification - Pont Bascule"
        message = f"""
        Bonjour {user.get_full_name() or user.username},
        
        Votre code de vérification est : {code}
        
        Ce code expire dans 15 minutes.
        
        Si vous n'avez pas demandé ce code, ignorez cet email.
        
        Cordialement,
        L'équipe Pont Bascule
        """
        
        try:
            send_mail(
                subject=subject,
                message=message,
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[email],
                fail_silently=False,
            )
            return True
        except Exception as e:
            print(f"Erreur lors de l'envoi de l'email: {e}")
            return False
    
    @staticmethod
    def verify_code(user, code, email):
        """Vérifie un code de vérification"""
        try:
            verification_code = EmailVerificationCode.objects.get(
                user=user,
                code=code,
                email=email,
                is_used=False
            )
            
            if verification_code.is_expired():
                return False, "Le code a expiré"
            
            # Marque le code comme utilisé
            verification_code.mark_as_used()
            return True, "Code vérifié avec succès"
            
        except EmailVerificationCode.DoesNotExist:
            return False, "Code invalide"
    
    @staticmethod
    def resend_verification_code(user, email):
        """Renvoie un nouveau code de vérification"""
        verification_code = EmailVerificationService.create_verification_code(user, email)
        
        if EmailVerificationService.send_verification_email(user, verification_code.code, email):
            return True, "Nouveau code envoyé avec succès"
        else:
            return False, "Erreur lors de l'envoi du code"


class LoginSecurityService:
    """Service pour la sécurité des connexions"""
    
    @staticmethod
    def record_login_attempt(user, ip_address, user_agent, success=False, two_factor_required=False, two_factor_success=False):
        """Enregistre une tentative de connexion"""
        LoginAttempt.objects.create(
            user=user,
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
            two_factor_required=two_factor_required,
            two_factor_success=two_factor_success
        )
    
    @staticmethod
    def check_suspicious_activity(user, ip_address):
        """Vérifie s'il y a une activité suspecte"""
        # Vérifie les tentatives échouées récentes
        recent_failed_attempts = LoginAttempt.objects.filter(
            user=user,
            success=False,
            created_at__gte=timezone.now() - timedelta(hours=1)
        ).count()
        
        # Vérifie les tentatives depuis différentes IPs
        recent_ips = LoginAttempt.objects.filter(
            user=user,
            created_at__gte=timezone.now() - timedelta(hours=24)
        ).values_list('ip_address', flat=True).distinct().count()
        
        return {
            'recent_failed_attempts': recent_failed_attempts,
            'recent_ips': recent_ips,
            'is_suspicious': recent_failed_attempts >= 5 or recent_ips >= 3
        }
    
    @staticmethod
    def should_require_2fa(user, ip_address):
        """Détermine si la 2FA est requise"""
        # Vérifie si l'utilisateur a activé la 2FA
        try:
            two_factor = user.two_factor_auth
            if not two_factor.is_enabled:
                return False
        except TwoFactorAuth.DoesNotExist:
            return False
        
        # Vérifie l'activité suspecte
        security_check = LoginSecurityService.check_suspicious_activity(user, ip_address)
        
        # Requiert la 2FA si activité suspecte ou première connexion depuis cette IP
        return security_check['is_suspicious'] or not LoginAttempt.objects.filter(
            user=user,
            ip_address=ip_address,
            success=True
        ).exists()
