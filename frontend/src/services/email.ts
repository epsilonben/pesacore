import nodemailer from 'nodemailer';

// Types pour les emails
export interface EmailOptions {
  to: string;
  subject: string;
  html: string;
  text?: string;
}

export interface UserActivationEmail {
  username: string;
  fullName: string;
  activationToken: string;
  activationUrl: string;
  expiresIn: string;
}

export interface EmailTemplate {
  subject: string;
  html: string;
  text: string;
}

class EmailService {
  private transporter!: nodemailer.Transporter;
  private isConfigured: boolean = false;

  constructor() {
    // Initialiser le transporteur de manière asynchrone
    this.initializeTransporter().catch(error => {
      console.error('❌ Erreur lors de l\'initialisation du service email:', error);
    });
  }

  private async initializeTransporter() {
    try {
      // Importer la configuration email
      const { getEmailConfig } = await import('../config/email');
      const config = getEmailConfig();
      
      this.transporter = nodemailer.createTransport({
        host: config.host,
        port: config.port,
        secure: config.secure,
        auth: {
          user: config.user,
          pass: config.pass
        },
        ignoreTLS: config.ignoreTLS
      });

      this.isConfigured = true;
      
    } catch (error) {
      console.error('❌ Erreur lors de la configuration du service email:', error);
      this.isConfigured = false;
    }
  }

  /**
   * Vérifier si le service email est configuré
   */
  isEmailConfigured(): boolean {
    return this.isConfigured;
  }

  /**
   * Envoyer un email
   */
  async sendEmail(options: EmailOptions): Promise<boolean> {
    if (!this.isConfigured) {
      return false;
    }

    try {
      const mailOptions = {
        from: (import.meta as any).env?.VITE_EMAIL_FROM || 'noreply@pontbascule.com',
        to: options.to,
        subject: options.subject,
        html: options.html,
        text: options.text || this.htmlToText(options.html)
      };

      await this.transporter.sendMail(mailOptions);
      return true;
    } catch (error) {
      console.error('❌ Erreur lors de l\'envoi de l\'email:', error);
      return false;
    }
  }

  /**
   * Envoyer un email d'activation de compte
   */
  async sendActivationEmail(userData: UserActivationEmail): Promise<boolean> {
    const template = this.getActivationEmailTemplate(userData);
    
    return this.sendEmail({
      to: userData.username, // En développement, on peut utiliser le username comme email
      subject: template.subject,
      html: template.html,
      text: template.text
    });
  }

  /**
   * Envoyer un email d'activation avec génération automatique de l'URL
   */
  async sendActivationEmailWithUrl(username: string, fullName: string, activationToken: string): Promise<boolean> {
    try {
      const { buildActivationUrl } = await import('../config/email');
      const activationUrl = buildActivationUrl(activationToken);
      
      const userData: UserActivationEmail = {
        username,
        fullName,
        activationToken,
        activationUrl,
        expiresIn: '24 heures'
      };
      
      return this.sendActivationEmail(userData);
    } catch (error) {
      console.error('❌ Erreur lors de la génération de l\'URL d\'activation:', error);
      return false;
    }
  }

  /**
   * Envoyer un email de notification
   */
  async sendNotificationEmail(to: string, subject: string, message: string): Promise<boolean> {
    const template = this.getNotificationEmailTemplate(subject, message);
    
    return this.sendEmail({
      to,
      subject: template.subject,
      html: template.html,
      text: template.text
    });
  }

  /**
   * Template pour l'email d'activation
   */
  private getActivationEmailTemplate(userData: UserActivationEmail): EmailTemplate {
    const subject = 'Activation de votre compte - Pesacore';
    
    const html = `
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Activation de compte</title>
        <style>
          body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
          .container { max-width: 600px; margin: 0 auto; padding: 20px; }
          .header { background: #f2750c; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }
          .content { background: #f9f9f9; padding: 20px; border-radius: 0 0 8px 8px; }
          .button { display: inline-block; background: #f2750c; color: white; padding: 12px 24px; text-decoration: none; border-radius: 6px; margin: 20px 0; }
          .footer { text-align: center; margin-top: 20px; color: #666; font-size: 14px; }
          .warning { background: #fff3cd; border: 1px solid #ffeaa7; padding: 15px; border-radius: 6px; margin: 20px 0; }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <h1>🎉 Bienvenue sur Pesacore !</h1>
          </div>
          <div class="content">
            <p>Bonjour <strong>${userData.fullName}</strong>,</p>
            
            <p>Votre compte a été créé avec succès sur la plateforme Pesacore.</p>
            
            <p>Pour activer votre compte et commencer à utiliser la plateforme, veuillez cliquer sur le bouton ci-dessous :</p>
            
            <div style="text-align: center;">
              <a href="${userData.activationUrl}" class="button">🔓 Activer mon compte</a>
            </div>
            
            <div class="warning">
              <strong>⚠️ Important :</strong> Ce lien d'activation expire dans <strong>${userData.expiresIn}</strong>.
              Si vous ne l'utilisez pas dans ce délai, vous devrez demander un nouveau lien.
            </div>
            
            <p>Si le bouton ne fonctionne pas, vous pouvez copier et coller ce lien dans votre navigateur :</p>
            <p style="word-break: break-all; background: #f8f9fa; padding: 10px; border-radius: 4px; font-family: monospace;">
              ${userData.activationUrl}
            </p>
            
            <p>Une fois votre compte activé, vous pourrez :</p>
            <ul>
              <li>Accéder à votre tableau de bord</li>
              <li>Gérer vos sites et rôles</li>
              <li>Utiliser toutes les fonctionnalités de la plateforme</li>
            </ul>
            
            <p>Si vous n'avez pas demandé la création de ce compte, veuillez ignorer cet email.</p>
            
            <p>Cordialement,<br>
            <strong>L'équipe Pesacore</strong></p>
          </div>
          <div class="footer">
            <p>Cet email a été envoyé automatiquement, merci de ne pas y répondre.</p>
            <p>© ${new Date().getFullYear()} Pesacore - Tous droits réservés</p>
          </div>
        </div>
      </body>
      </html>
    `;

    const text = `
      Bienvenue sur Pesacore !
      
      Bonjour ${userData.fullName},
      
      Votre compte a été créé avec succès sur la plateforme Pesacore.
      
      Pour activer votre compte et commencer à utiliser la plateforme, veuillez utiliser ce lien :
      ${userData.activationUrl}
      
      IMPORTANT : Ce lien d'activation expire dans ${userData.expiresIn}.
      
      Une fois votre compte activé, vous pourrez accéder à votre tableau de bord et utiliser toutes les fonctionnalités de la plateforme.
      
      Si vous n'avez pas demandé la création de ce compte, veuillez ignorer cet email.
      
      Cordialement,
      L'équipe Pesacore
      
      © ${new Date().getFullYear()} Pesacore - Tous droits réservés
    `;

    return { subject, html, text };
  }

  /**
   * Template pour les emails de notification
   */
  private getNotificationEmailTemplate(subject: string, message: string): EmailTemplate {
    const html = `
      <!DOCTYPE html>
      <html lang="fr">
      <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>${subject}</title>
        <style>
          body { font-family: Arial, sans-serif; line-height: 1.6; color: #333; }
          .container { max-width: 600px; margin: 0 auto; padding: 20px; }
          .header { background: #f2750c; color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }
          .content { background: #f9f9f9; padding: 20px; border-radius: 0 0 8px 8px; }
          .footer { text-align: center; margin-top: 20px; color: #666; font-size: 14px; }
        </style>
      </head>
      <body>
        <div class="container">
          <div class="header">
            <h1>📢 ${subject}</h1>
          </div>
          <div class="content">
            ${message}
          </div>
          <div class="footer">
            <p>© ${new Date().getFullYear()} Pesacore - Tous droits réservés</p>
          </div>
        </div>
      </body>
      </html>
    `;

    const text = `
      ${subject}
      
      ${message}
      
      © ${new Date().getFullYear()} Pesacore - Tous droits réservés
    `;

    return { subject, html, text };
  }

  /**
   * Convertir du HTML en texte brut
   */
  private htmlToText(html: string): string {
    return html
      .replace(/<[^>]*>/g, '') // Supprimer les balises HTML
      .replace(/&nbsp;/g, ' ') // Remplacer les espaces insécables
      .replace(/&amp;/g, '&') // Remplacer les caractères HTML
      .replace(/&lt;/g, '<')
      .replace(/&gt;/g, '>')
      .replace(/&quot;/g, '"')
      .replace(/\s+/g, ' ') // Normaliser les espaces
      .trim();
  }

  /**
   * Tester la configuration email
   */
  async testConnection(): Promise<boolean> {
    if (!this.isConfigured) {
      return false;
    }

    try {
      await this.transporter.verify();
      return true;
    } catch (error) {
      console.error('❌ Erreur lors du test de connexion email:', error);
      return false;
    }
  }
}

// Instance singleton du service email
const emailService = new EmailService();

export default emailService;
