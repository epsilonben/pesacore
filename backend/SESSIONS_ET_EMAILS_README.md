# Sessions Utilisateur et Emails de Bienvenue - Pesacore

## Vue d'ensemble

Ce document décrit les nouvelles fonctionnalités implémentées pour la gestion des sessions utilisateur et l'envoi d'emails de bienvenue dans l'application Pesacore.

## Modèles Créés

### 1. UserSession

Le modèle `UserSession` gère les sessions utilisateur par site avec les fonctionnalités suivantes :

#### Champs principaux :
- **user** : Utilisateur de la session
- **site** : Site de la session
- **session_type** : Type de session ('permanent' ou 'temporaire')
- **max_sessions** : Nombre maximum de sessions simultanées
- **session_timeout** : Timeout de la session en minutes (0 = permanent)
- **allowed_hours_start/end** : Plage horaire d'accès
- **permissions** : Permissions de session (surcharge du rôle)
- **restrictions** : Limites d'appareils, IPs autorisées, etc.

#### Fonctionnalités :
- Gestion des permissions par session (surcharge du rôle)
- Validation des heures d'accès
- Contrôle des sessions simultanées
- Logs d'audit pour toutes les modifications

### 2. WelcomeEmail

Le modèle `WelcomeEmail` gère l'envoi d'emails de bienvenue avec :

#### Champs principaux :
- **user** : Utilisateur destinataire
- **template_name** : Template d'email à utiliser
- **context_data** : Données contextuelles pour le template
- **status** : Statut de l'envoi (PENDING, SENT, FAILED)
- **retry_count** : Nombre de tentatives d'envoi

#### Fonctionnalités :
- Gestion des tentatives d'envoi
- Logs d'audit pour le suivi
- Support de templates personnalisés

## API Endpoints

### Sessions Utilisateur

#### 1. Liste des sessions
```
GET /api/v1/administration/sessions/
```

#### 2. Détails d'une session
```
GET /api/v1/administration/sessions/{id}/
```

#### 3. Créer une session
```
POST /api/v1/administration/sessions/
```

#### 4. Mettre à jour une session
```
PUT/PATCH /api/v1/administration/sessions/{id}/
```

#### 5. Supprimer une session
```
DELETE /api/v1/administration/sessions/{id}/
```

#### 6. Mettre à jour une permission
```
POST /api/v1/administration/sessions/{id}/update-permission/
```

#### 7. Activer/Désactiver une session
```
POST /api/v1/administration/sessions/{id}/activate/
```

#### 8. Résumé des sessions d'un utilisateur
```
GET /api/v1/administration/sessions/user-summary/?user_id={id}
```

#### 9. Sessions d'un utilisateur spécifique
```
GET /api/v1/administration/sessions/user/{user_id}/
```

#### 10. Créer des sessions en lot
```
POST /api/v1/administration/sessions/user/{user_id}/bulk-create/
```

### Emails de Bienvenue

#### 1. Envoyer un email de bienvenue
```
POST /api/v1/administration/welcome-emails/send/
```

**Données requises :**
```json
{
    "user_id": 123,
    "template_name": "welcome_user",
    "custom_subject": "Bienvenue personnalisé",
    "include_site_info": true,
    "include_credentials": true,
    "additional_message": "Message additionnel"
}
```

## Utilisation Frontend

### 1. Configuration des Sessions

Les sessions peuvent être configurées depuis la page `UserSessionConfigPage` avec :
- Type de session (permanent/temporaire)
- Timeout de session
- Permissions personnalisées
- Restrictions d'accès

### 2. Envoi d'Emails de Bienvenue

L'email de bienvenue est automatiquement proposé après la configuration des sessions, avec options pour :
- Inclure les informations des sites assignés
- Inclure les informations de connexion
- Ajouter un message personnalisé
- Choisir le template approprié

## Configuration des Emails

### Variables d'environnement requises :

```bash
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@pontbascule.ci
FRONTEND_URL=https://app.pontbascule.ci
```

### Templates disponibles :
- `welcome_user` : Utilisateur standard
- `welcome_admin` : Administrateur
- `welcome_supervisor` : Superviseur

## Sécurité et Audit

### Logs d'Audit

Toutes les actions importantes sont loggées dans le modèle `AuditLog` :
- Création/modification de sessions
- Changements de permissions
- Envoi d'emails de bienvenue
- Activation/désactivation de sessions

### Permissions

- **IsAdminUser** : Requis pour la plupart des opérations
- **IsAuthenticated** : Requis pour la consultation des sessions

## Exemples d'Utilisation

### 1. Créer une session pour un utilisateur

```python
from administration.models import UserSession
from administration.serializers import UserSessionSerializer

session_data = {
    'user': user,
    'site': site,
    'session_type': 'temporaire',
    'max_sessions': 3,
    'session_timeout': 480,
    'can_read': True,
    'can_write': None,  # Utiliser les permissions du rôle
    'device_limit': 2
}

session = UserSession.objects.create(**session_data)
```

### 2. Envoyer un email de bienvenue

```python
from administration.views import send_welcome_email

data = {
    'user_id': 123,
    'template_name': 'welcome_user',
    'include_site_info': True,
    'include_credentials': True
}

response = send_welcome_email(request, data)
```

## Migration et Déploiement

### 1. Appliquer les migrations

```bash
python manage.py makemigrations administration
python manage.py migrate
```

### 2. Vérifier la configuration

```bash
python manage.py check
```

### 3. Tester les endpoints

```bash
python manage.py runserver
# Tester les endpoints avec curl ou Postman
```

## Support et Maintenance

### Monitoring

- Surveiller les logs d'audit pour détecter les anomalies
- Vérifier le statut des emails de bienvenue
- Contrôler les sessions actives et leurs permissions

### Maintenance

- Nettoyer régulièrement les sessions expirées
- Vérifier la configuration des emails
- Mettre à jour les templates d'emails selon les besoins

## Notes Importantes

1. **Permissions de Session** : Les permissions de session peuvent surcharger celles du rôle, mais `null` signifie "utiliser le rôle"
2. **Sessions Permanentes** : Le timeout doit être 0 pour les sessions permanentes
3. **Emails** : Configurez correctement SMTP avant d'utiliser la fonctionnalité d'emails
4. **Audit** : Toutes les actions sont loggées pour la traçabilité

## Prochaines Étapes

- Implémentation de templates HTML pour les emails
- Gestion des notifications push
- Intégration avec un système de gestion des sessions plus avancé
- Support des webhooks pour les actions importantes
