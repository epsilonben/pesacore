# Service Email - Documentation Complète

## 🎯 Vue d'ensemble

Le service email permet d'envoyer des emails automatiques depuis l'application frontend, notamment pour l'activation de comptes utilisateur et les notifications.

## 📦 Dépendances Installées

```bash
npm install nodemailer @types/nodemailer email-templates
```

## 🏗️ Architecture

### Services
- **`emailService`** : Service principal pour l'envoi d'emails
- **Configuration automatique** basée sur l'environnement

### Composants
- **`EmailTest`** : Interface de test et diagnostic du service email

## ⚙️ Configuration

### Variables d'Environnement

#### Développement (Mailhog)
```bash
# .env.local
VITE_EMAIL_HOST=localhost
VITE_EMAIL_PORT=1025
VITE_EMAIL_USER=
VITE_EMAIL_PASS=
VITE_EMAIL_FROM=noreply@pontbascule.com
```

#### Production (SMTP réel)
```bash
# .env.production
VITE_EMAIL_HOST=smtp.gmail.com
VITE_EMAIL_PORT=587
VITE_EMAIL_USER=votre-email@gmail.com
VITE_EMAIL_PASS=votre-mot-de-passe-app
VITE_EMAIL_FROM=noreply@pontbascule.com
```

### Configuration Automatique

Le service détecte automatiquement l'environnement :
- **Development** : Configuration Mailhog (localhost:1025)
- **Production** : Configuration SMTP réel

## 🚀 Utilisation

### Service Email Principal

```tsx
import emailService from '../services/email';

// Vérifier la configuration
if (emailService.isEmailConfigured()) {
  console.log('Service email opérationnel');
}

// Envoyer un email simple
const success = await emailService.sendNotificationEmail(
  'user@example.com',
  'Sujet',
  'Message HTML'
);

// Envoyer un email d'activation
const success = await emailService.sendActivationEmailWithUrl(
  'username',
  'Nom Complet',
  'token_activation'
);
```

### Intégration avec le Service Utilisateur

Le service utilisateur envoie automatiquement un email d'activation lors de la création d'un compte :

```tsx
import userService from '../services/users';

// Création d'utilisateur avec envoi automatique d'email
const user = await userService.createUser(userData);
// L'email d'activation est envoyé automatiquement si le service est configuré
```

## 📧 Templates d'Email

### Email d'Activation

- **Sujet** : "Activation de votre compte - Pesacore"
- **Contenu** : Template HTML responsive avec bouton d'activation
- **Fonctionnalités** :
  - Lien d'activation cliquable
  - Avertissement d'expiration
  - Instructions d'utilisation
  - Design responsive

### Email de Notification

- **Sujet** : Personnalisable
- **Contenu** : HTML personnalisé avec fallback texte
- **Utilisation** : Notifications générales, alertes, etc.

## 🧪 Tests et Diagnostic

### Composant EmailTest

Accédez à `/administration/email-test` pour :

1. **Vérifier la configuration** actuelle
2. **Tester la connexion** SMTP
3. **Envoyer des emails** de test
4. **Diagnostiquer** les problèmes

### Tests Disponibles

- ✅ **Test de connexion** : Vérifie la connectivité SMTP
- ✅ **Test d'envoi simple** : Email de notification basique
- ✅ **Test d'activation** : Email d'activation complet

## 🔧 Configuration Mailhog (Développement)

### Installation

```bash
# Docker
docker run -d --name mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog

# Ou via package manager
go install github.com/mailhog/MailHog@latest
```

### Interface Web

Accédez à `http://localhost:8025` pour voir les emails capturés.

## 🚀 Configuration Production

### Gmail

```typescript
// Configuration Gmail
{
  host: 'smtp.gmail.com',
  port: 587,
  secure: false,
  auth: {
    user: 'votre-email@gmail.com',
    pass: 'mot-de-passe-app' // Utilisez un mot de passe d'application
  }
}
```

### SendGrid

```typescript
// Configuration SendGrid
{
  host: 'smtp.sendgrid.net',
  port: 587,
  secure: false,
  auth: {
    user: 'apikey',
    pass: 'votre-api-key-sendgrid'
  }
}
```

### Autres Fournisseurs

- **AWS SES** : Service email d'Amazon
- **Mailgun** : Service email pour développeurs
- **Postmark** : Email transactionnel

## 📋 Gestion des Erreurs

### Types d'Erreurs

1. **Configuration manquante** : Variables d'environnement non définies
2. **Connexion échouée** : Serveur SMTP inaccessible
3. **Authentification échouée** : Identifiants incorrects
4. **Envoi échoué** : Problème lors de l'envoi

### Logs et Debugging

```typescript
// Vérifier la configuration
console.log('Email configuré:', emailService.isEmailConfigured());

// Tester la connexion
const isConnected = await emailService.testConnection();
console.log('Connexion OK:', isConnected);

// Logs automatiques
// ✅ Service email configuré avec succès
// 📧 Configuration: { host: 'localhost', port: 1025 }
// ✅ Email envoyé avec succès: <messageId>
```

## 🔒 Sécurité

### Bonnes Pratiques

- ✅ **Variables d'environnement** pour les secrets
- ✅ **Authentification SMTP** sécurisée
- ✅ **Validation des emails** avant envoi
- ✅ **Rate limiting** pour éviter le spam
- ✅ **Logs d'audit** pour tracer les envois

### Protection contre le Spam

- Limitation du nombre d'emails par utilisateur
- Validation des adresses email
- Templates anti-spam
- Monitoring des envois

## 📊 Monitoring et Métriques

### Métriques à Surveiller

- **Taux de succès** des envois
- **Temps de livraison** moyen
- **Taux de rebond** (bounce rate)
- **Taux d'ouverture** des emails
- **Taux de clic** sur les liens

### Alertes

- Échec de connexion SMTP
- Taux d'erreur élevé
- Quota d'envoi atteint
- Problèmes de délivrabilité

## 🚨 Dépannage

### Problèmes Courants

#### 1. Service non configuré
```
❌ Service email non configuré
```
**Solution** : Vérifiez les variables d'environnement

#### 2. Connexion échouée
```
❌ Échec de la connexion email
```
**Solution** : Vérifiez l'accessibilité du serveur SMTP

#### 3. Authentification échouée
```
❌ Erreur d'authentification SMTP
```
**Solution** : Vérifiez les identifiants

#### 4. Port bloqué
```
❌ Connexion refusée sur le port
```
**Solution** : Vérifiez le pare-feu et la configuration réseau

### Commandes de Diagnostic

```bash
# Tester la connectivité SMTP
telnet smtp.gmail.com 587

# Vérifier les logs
npm run dev | grep -i email

# Tester avec curl (si supporté)
curl -v smtp://localhost:1025
```

## 📚 Ressources

- [Documentation Nodemailer](https://nodemailer.com/)
- [Configuration SMTP Gmail](https://support.google.com/mail/answer/7126229)
- [Mailhog Documentation](https://github.com/mailhog/MailHog)
- [Best Practices Email](https://www.emailjs.com/docs/best-practices/)

## 🔄 Maintenance

### Tâches Régulières

- **Vérification** de la configuration
- **Test** de la connectivité
- **Mise à jour** des templates
- **Monitoring** des performances
- **Nettoyage** des logs

### Mise à Jour

```bash
# Mettre à jour Nodemailer
npm update nodemailer

# Vérifier la compatibilité
npm audit
```

---

**Note** : Ce service email est conçu pour le développement et les petites applications. Pour une utilisation en production à grande échelle, considérez l'utilisation de services d'email dédiés comme SendGrid, Mailgun ou AWS SES.
