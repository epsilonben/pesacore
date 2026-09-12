"""
Service d'envoi d'emails pour les tickets de pesée.
"""
import base64
import logging
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils import timezone
from .models import Email

logger = logging.getLogger(__name__)


class EmailService:
    """Service pour l'envoi d'emails avec pièces jointes."""
    
    def __init__(self):
        self.from_email = getattr(settings, 'DEFAULT_FROM_EMAIL', 'noreply@cajou.ci')
        self.site_name = getattr(settings, 'SITE_NAME', 'Pesacore')
    
    def send_weighing_ticket_email(self, email_data):
        """
        Envoyer un email avec le ticket de pesée en pièce jointe.
        
        Args:
            email_data (dict): Données de l'email contenant:
                - weighing_id: ID de la pesée
                - recipients: Liste des destinataires
                - cc: Liste des copies
                - bcc: Liste des copies cachées
                - subject: Sujet de l'email
                - message: Message de l'email
                - pdf_content: Contenu PDF en base64
                - pdf_filename: Nom du fichier PDF
        
        Returns:
            dict: Résultat de l'envoi
        """
        try:
            # Récupérer l'enregistrement email
            email_record = Email.objects.get(id=email_data.get('email_id'))
            
            # Créer l'email
            email = EmailMultiAlternatives(
                subject=email_record.subject,
                body=email_record.message,
                from_email=self.from_email,
                to=email_record.recipients,
                cc=email_record.cc,
                bcc=email_record.bcc
            )
            
            # Ajouter la pièce jointe PDF
            pdf_content = base64.b64decode(email_record.pdf_content)
            email.attach(
                filename=email_record.pdf_filename,
                content=pdf_content,
                mimetype='application/pdf'
            )
            
            # Envoyer l'email
            result = email.send()
            
            if result:
                # Mettre à jour le statut
                email_record.status = 'SENT'
                email_record.sent_at = timezone.now()
                email_record.save()
                
                logger.info(f"Email envoyé avec succès pour la pesée {email_record.pesee.reference}")
                return {
                    'success': True,
                    'message': 'Email envoyé avec succès',
                    'email_id': email_record.id
                }
            else:
                # Marquer comme échec
                email_record.status = 'FAILED'
                email_record.error_message = 'Échec de l\'envoi'
                email_record.save()
                
                logger.error(f"Échec de l'envoi de l'email pour la pesée {email_record.pesee.reference}")
                return {
                    'success': False,
                    'message': 'Échec de l\'envoi de l\'email',
                    'email_id': email_record.id
                }
                
        except Email.DoesNotExist:
            logger.error(f"Email avec l'ID {email_data.get('email_id')} non trouvé")
            return {
                'success': False,
                'message': 'Email non trouvé'
            }
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de l'email: {str(e)}")
            
            # Mettre à jour le statut d'erreur
            try:
                email_record = Email.objects.get(id=email_data.get('email_id'))
                email_record.status = 'FAILED'
                email_record.error_message = str(e)
                email_record.save()
            except:
                pass
            
            return {
                'success': False,
                'message': f'Erreur lors de l\'envoi: {str(e)}'
            }
    
    def send_bulk_emails(self, email_list):
        """
        Envoyer plusieurs emails en lot.
        
        Args:
            email_list (list): Liste des données d'emails
        
        Returns:
            dict: Résultat de l'envoi en lot
        """
        results = []
        success_count = 0
        error_count = 0
        
        for email_data in email_list:
            result = self.send_weighing_ticket_email(email_data)
            results.append(result)
            
            if result['success']:
                success_count += 1
            else:
                error_count += 1
        
        return {
            'success': error_count == 0,
            'message': f'{success_count} emails envoyés, {error_count} échecs',
            'results': results,
            'success_count': success_count,
            'error_count': error_count
        }
    
    def get_email_template_context(self, weighing):
        """
        Générer le contexte pour le template d'email.
        
        Args:
            weighing: Instance de la pesée
        
        Returns:
            dict: Contexte pour le template
        """
        return {
            'weighing': weighing,
            'site_name': self.site_name,
            'from_email': self.from_email,
            'weighing_date': weighing.created_at.strftime('%d/%m/%Y'),
            'weighing_time': weighing.created_at.strftime('%H:%M'),
        }


# Instance globale du service
email_service = EmailService()
