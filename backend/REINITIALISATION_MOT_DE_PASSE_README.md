# Réinitialisation de Mot de Passe - Pesacore

## Vue d'ensemble

Ce document décrit l'endpoint de réinitialisation de mot de passe implémenté dans l'application Pesacore. Cet endpoint permet aux administrateurs de réinitialiser le mot de passe d'un utilisateur et d'envoyer automatiquement un email avec le nouveau mot de passe.

## Endpoint

### URL
```
POST /api/v1/reset-password/
```

### Authentification
- **Permission requise** : `IsAdminUser` (seuls les administrateurs peuvent utiliser cet endpoint)
- **Méthode** : POST
- **Content-Type** : `application/json`

## Paramètres de la Requête

### Body JSON
```json
{
    "user_id": 123,
    "reason": "Réinitialisation administrative",
    "send_email": true,
    "force_change": true
}
```

#### Champs
- **`user_id`** (obligatoire) : ID de l'utilisateur dont le mot de passe doit être réinitialisé
- **`reason`** (optionnel) : Raison de la réinitialisation (défaut: "Réinitialisation administrative")
- **`send_email`** (optionnel) : Envoyer un email avec le nouveau mot de passe (défaut: true)
- **`force_change`** (optionnel) : Forcer le changement de mot de passe à la prochaine connexion (défaut: true)

## Réponse

### Succès (200 OK)
```json
{
    "success": true,
    "message": "Mot de passe réinitialisé avec succès",
    "user_id": 123,
    "username": "john_doe",
    "email_sent": "john@example.com",
    "force_change": true
}
```

### Erreur (400 Bad Request)
```json
{
    "user_id": ["L'utilisateur n'existe pas."]
}
```

### Erreur (404 Not Found)
```json
{
    "error": "Utilisateur non trouvé"
}
```

### Erreur (500 Internal Server Error)
```json
{
    "error": "Erreur lors de la réinitialisation: [détails de l'erreur]"
}
```

## Fonctionnalités

### 1. Génération de Mot de Passe Sécurisé
- Génère automatiquement un mot de passe de 12 caractères
- Utilise des caractères alphanumériques et des symboles spéciaux
- Respecte les bonnes pratiques de sécurité

### 2. Envoi d'Email Automatique
- Envoie un email au format texte
- Inclut le nouveau mot de passe
- Contient des instructions de sécurité
- Mentionne l'administrateur qui a effectué l'action

### 3. Audit et Traçabilité
- Crée un log d'audit pour chaque réinitialisation
- Enregistre les détails de l'action
- Trace l'IP et l'agent utilisateur de l'administrateur
- Enregistre l'email envoyé dans la table `WelcomeEmail`

### 4. Gestion des Erreurs
- Validation des données d'entrée
- Gestion gracieuse des erreurs d'envoi d'email
- Messages d'erreur informatifs
- Rollback automatique en cas d'échec

## Exemple d'Utilisation

### cURL
```bash
curl -X POST \
  http://localhost:8000/api/v1/reset-password/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <token_admin>" \
  -d '{
    "user_id": 123,
    "reason": "Mot de passe oublié",
    "send_email": true,
    "force_change": true
  }'
```

### Python (requests)
```python
import requests

url = "http://localhost:8000/api/v1/reset-password/"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer <token_admin>"
}
data = {
    "user_id": 123,
    "reason": "Mot de passe oublié",
    "send_email": True,
    "force_change": True
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

### JavaScript (fetch)
```javascript
const response = await fetch('/api/v1/reset-password/', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
        'Authorization': 'Bearer <token_admin>'
    },
    body: JSON.stringify({
        user_id: 123,
        reason: 'Mot de passe oublié',
        send_email: true,
        force_change: true
    })
});

const result = await response.json();
console.log(result);
```

## Sécurité

### Contrôles d'Accès
- Seuls les administrateurs peuvent utiliser cet endpoint
- Vérification de l'existence de l'utilisateur cible
- Validation des données d'entrée

### Traçabilité
- Toutes les actions sont enregistrées dans les logs d'audit
- Traçage de l'administrateur qui effectue l'action
- Horodatage précis de chaque opération

### Gestion des Mots de Passe
- Génération de mots de passe sécurisés
- Pas de stockage en clair des mots de passe
- Hachage automatique avec Django

## Configuration

### Variables d'Environnement
```bash
# Configuration des emails
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@pontbascule.ci

# URL du frontend
FRONTEND_URL=https://app.pontbascule.ci

# Nom du site
SITE_NAME=Pesacore
```

### Modèles de Base de Données
- **`User`** : Modèle utilisateur Django
- **`AuditLog`** : Logs d'audit des actions
- **`WelcomeEmail`** : Enregistrement des emails envoyés

## Dépannage

### Erreurs Communes

#### 1. "L'utilisateur n'existe pas"
- Vérifiez que l'ID utilisateur est correct
- Assurez-vous que l'utilisateur existe dans la base de données

#### 2. "Erreur lors de l'envoi de l'email"
- Vérifiez la configuration SMTP
- Assurez-vous que l'utilisateur a une adresse email valide
- Consultez les logs Django pour plus de détails

#### 3. "Permission refusée"
- Vérifiez que l'utilisateur connecté est un administrateur
- Assurez-vous que le token d'authentification est valide

### Logs et Monitoring
- Consultez les logs Django pour les erreurs détaillées
- Surveillez la table `AuditLog` pour tracer les actions
- Vérifiez la table `WelcomeEmail` pour les emails envoyés

## Évolutions Futures

### Fonctionnalités Prévues
- Support des templates HTML pour les emails
- Notifications push en temps réel
- Historique des réinitialisations par utilisateur
- Expiration automatique des mots de passe temporaires

### Améliorations Techniques
- Rate limiting pour prévenir les abus
- Validation plus stricte des mots de passe
- Support de l'authentification à deux facteurs
- Intégration avec des services d'email tiers

## Support

Pour toute question ou problème avec cet endpoint, consultez :
1. Les logs Django pour les erreurs techniques
2. La documentation de l'API
3. L'équipe de développement

---

**Note** : Cet endpoint est critique pour la sécurité. Utilisez-le avec précaution et assurez-vous de respecter les politiques de sécurité de votre organisation.
