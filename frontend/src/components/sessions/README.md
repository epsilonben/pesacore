# Gestion des Sessions Actives

## Vue d'ensemble

Le système de gestion des sessions actives permet de :
- Détecter automatiquement les informations de l'appareil utilisateur
- Suivre les sessions actives sur différents appareils
- Permettre aux utilisateurs de terminer des sessions à distance
- Maintenir la sécurité en gérant les sessions expirées

## Architecture

### Backend (Django)

#### Modèles
- **UserSession** : Stocke les informations des sessions actives
  - `user` : Référence vers l'utilisateur
  - `session_key` : Clé unique de la session Django
  - `device_name`, `device_type`, `browser`, `os` : Informations de l'appareil
  - `ip_address`, `location` : Informations de localisation
  - `is_active`, `expires_at` : Gestion du cycle de vie
  - `created_at`, `last_activity` : Suivi temporel

#### API Endpoints
- `GET /api/v1/sessions/sessions/` : Liste des sessions actives
- `POST /api/v1/sessions/sessions/` : Créer/mettre à jour une session
- `DELETE /api/v1/sessions/sessions/{id}/` : Terminer une session
- `POST /api/v1/sessions/sessions/terminate_all_others/` : Terminer toutes les autres sessions
- `POST /api/v1/sessions/sessions/update_activity/` : Mettre à jour l'activité
- `GET /api/v1/sessions/sessions/current_session/` : Session actuelle
- `POST /api/v1/sessions/sessions/cleanup_expired/` : Nettoyer les sessions expirées

### Frontend (React)

#### Services
- **sessionsService** : Service principal pour les interactions API
- **useSessionManager** : Hook pour l'initialisation automatique
- **useActiveSessions** : Hook pour la gestion des sessions avec état

#### Composants
- **SessionInitializer** : Composant d'initialisation automatique
- **ActiveSessionsPage** : Page de gestion des sessions

## Fonctionnalités

### Détection Automatique
- Détection du type d'appareil (desktop, mobile, tablet)
- Identification du navigateur et de l'OS
- Génération automatique du nom d'appareil
- Détection de l'adresse IP

### Gestion des Sessions
- Création automatique lors de la connexion
- Mise à jour périodique de l'activité (toutes les 5 minutes)
- Mise à jour lors des interactions utilisateur
- Nettoyage automatique des sessions expirées

### Interface Utilisateur
- Affichage de toutes les sessions actives
- Indication de la session actuelle
- Actions pour terminer des sessions spécifiques
- Bouton pour terminer toutes les autres sessions
- Nettoyage des sessions expirées

## Sécurité

### Mesures Implémentées
- Sessions avec expiration automatique (30 jours par défaut)
- Impossible de terminer sa propre session actuelle
- Nettoyage automatique des sessions expirées
- Suivi de l'activité pour détecter les sessions inactives

### Bonnes Pratiques
- Terminer les sessions sur les appareils non utilisés
- Surveiller régulièrement les sessions actives
- Utiliser des mots de passe forts
- Activer l'authentification à deux facteurs si disponible

## Utilisation

### Initialisation Automatique
Le système s'initialise automatiquement au chargement de l'application via le `SessionInitializer` dans `App.tsx`.

### Gestion Manuelle
Les utilisateurs peuvent accéder à la page "Sessions Actives" pour :
- Voir toutes leurs sessions
- Terminer des sessions spécifiques
- Nettoyer les sessions expirées
- Terminer toutes les autres sessions

### API Usage
```typescript
// Récupérer les sessions actives
const sessions = await sessionsService.getActiveSessions();

// Terminer une session
await sessionsService.terminateSession(sessionId);

// Terminer toutes les autres sessions
await sessionsService.terminateAllOtherSessions();

// Mettre à jour l'activité
await sessionsService.updateCurrentSessionActivity();
```

## Configuration

### Backend
- Durée d'expiration des sessions : 30 jours (modifiable dans le modèle)
- Intervalle de mise à jour de l'activité : 5 minutes
- Nettoyage automatique des sessions expirées

### Frontend
- Détection automatique des interactions utilisateur
- Mise à jour périodique de l'activité
- Interface responsive pour tous les appareils

## Monitoring

### Métriques Disponibles
- Nombre total de sessions actives
- Sessions par type d'appareil
- Sessions par localisation
- Taux d'expiration des sessions
- Activité des utilisateurs

### Logs
- Création de nouvelles sessions
- Terminaison de sessions
- Erreurs de détection d'appareil
- Nettoyage des sessions expirées
