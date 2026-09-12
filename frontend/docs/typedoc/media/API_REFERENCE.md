# 📊 API Reference

## Vue d'ensemble

Cette documentation couvre l'API REST de l'application Pont Bascule CCA, incluant les endpoints, formats de données, authentification et codes d'erreur.

## 🔐 Authentification

### Méthode d'Authentification
L'API utilise l'authentification JWT (JSON Web Token) avec refresh automatique.

### Headers Requis
```http
Authorization: Bearer <jwt_token>
Content-Type: application/json
Accept: application/json
```

### Endpoints d'Authentification

#### POST `/auth/login`
**Description** : Connexion utilisateur
**Body** :
```json
{
  "username": "string",
  "password": "string",
  "remember_me": boolean
}
```
**Response** :
```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "refresh_token": "string",
    "user": {
      "id": "string",
      "username": "string",
      "email": "string",
      "permissions": ["string"],
      "site": {
        "id": "string",
        "name": "string"
      }
    }
  }
}
```

#### POST `/auth/refresh`
**Description** : Renouvellement du token
**Body** :
```json
{
  "refresh_token": "string"
}
```
**Response** :
```json
{
  "success": true,
  "data": {
    "access_token": "string",
    "refresh_token": "string"
  }
}
```

#### POST `/auth/logout`
**Description** : Déconnexion utilisateur
**Response** :
```json
{
  "success": true,
  "message": "Déconnexion réussie"
}
```

#### POST `/auth/2fa/enable`
**Description** : Activation de l'authentification 2FA
**Response** :
```json
{
  "success": true,
  "data": {
    "qr_code": "string",
    "secret": "string"
  }
}
```

#### POST `/auth/2fa/verify`
**Description** : Vérification du code 2FA
**Body** :
```json
{
  "token": "string"
}
```
**Response** :
```json
{
  "success": true,
  "message": "2FA activé avec succès"
}
```

## ⚖️ API Pesées

### Endpoints Principaux

#### GET `/weighing/pesees/`
**Description** : Liste des pesées avec pagination
**Query Parameters** :
- `page` : Numéro de page (défaut: 1)
- `page_size` : Taille de page (défaut: 20)
- `search` : Recherche textuelle
- `date_from` : Date de début (YYYY-MM-DD)
- `date_to` : Date de fin (YYYY-MM-DD)
- `vehicle` : Filtre par véhicule
- `product` : Filtre par produit
- `status` : Filtre par statut

**Response** :
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "vehicle": {
        "id": "string",
        "plate": "string",
        "type": "string",
        "driver": {
          "id": "string",
          "name": "string",
          "license": "string"
        }
      },
      "product": {
        "id": "string",
        "name": "string",
        "type": "string",
        "quality": "string"
      },
      "weights": {
        "empty": 1000.5,
        "loaded": 2500.0,
        "net": 1499.5
      },
      "timestamps": {
        "created_at": "2025-01-21T10:30:00Z",
        "updated_at": "2025-01-21T10:30:00Z",
        "weighed_at": "2025-01-21T10:30:00Z"
      },
      "status": "completed",
      "notes": "string",
      "site": {
        "id": "string",
        "name": "string"
      }
    }
  ],
  "count": 150,
  "page": 1,
  "pages": 8,
  "page_size": 20,
  "next": "string",
  "previous": null
}
```

#### GET `/weighing/pesees/{id}/`
**Description** : Détails d'une pesée
**Response** :
```json
{
  "success": true,
  "data": {
    "id": "string",
    "vehicle": { /* véhicule complet */ },
    "product": { /* produit complet */ },
    "weights": { /* poids complets */ },
    "quality_analysis": {
      "moisture": 12.5,
      "protein": 14.2,
      "impurities": 2.1,
      "grade": "A"
    },
    "tickets": [
      {
        "id": "string",
        "type": "delivery",
        "generated_at": "2025-01-21T10:30:00Z",
        "url": "string"
      }
    ],
    "timestamps": { /* timestamps complets */ },
    "status": "completed",
    "notes": "string",
    "site": { /* site complet */ }
  }
}
```

#### POST `/weighing/pesees/`
**Description** : Création d'une nouvelle pesée
**Body** :
```json
{
  "vehicle_id": "string",
  "product_id": "string",
  "weights": {
    "empty": 1000.5,
    "loaded": 2500.0
  },
  "notes": "string",
  "site_id": "string"
}
```
**Response** :
```json
{
  "success": true,
  "data": {
    "id": "string",
    "vehicle": { /* véhicule */ },
    "product": { /* produit */ },
    "weights": {
      "empty": 1000.5,
      "loaded": 2500.0,
      "net": 1499.5
    },
    "status": "pending",
    "timestamps": {
      "created_at": "2025-01-21T10:30:00Z",
      "updated_at": "2025-01-21T10:30:00Z"
    }
  }
}
```

#### PUT `/weighing/pesees/{id}/`
**Description** : Modification d'une pesée
**Body** :
```json
{
  "weights": {
    "empty": 1000.0,
    "loaded": 2500.5
  },
  "notes": "string",
  "status": "completed"
}
```
**Response** :
```json
{
  "success": true,
  "data": {
    "id": "string",
    "weights": {
      "empty": 1000.0,
      "loaded": 2500.5,
      "net": 1500.5
    },
    "status": "completed",
    "updated_at": "2025-01-21T11:00:00Z"
  }
}
```

#### DELETE `/weighing/pesees/{id}/`
**Description** : Suppression d'une pesée
**Response** :
```json
{
  "success": true,
  "message": "Pesée supprimée avec succès"
}
```

## 🚛 API Véhicules

#### GET `/vehicles/`
**Description** : Liste des véhicules
**Query Parameters** :
- `search` : Recherche par plaque ou nom
- `type` : Filtre par type de véhicule
- `driver` : Filtre par chauffeur

**Response** :
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "plate": "AB-123-CD",
      "type": "truck",
      "brand": "string",
      "model": "string",
      "year": 2020,
      "capacity": 3000.0,
      "driver": {
        "id": "string",
        "name": "string",
        "license": "string",
        "phone": "string"
      },
      "transport_company": {
        "id": "string",
        "name": "string",
        "contact": "string"
      },
      "created_at": "2025-01-21T10:30:00Z",
      "updated_at": "2025-01-21T10:30:00Z"
    }
  ]
}
```

#### POST `/vehicles/`
**Description** : Création d'un véhicule
**Body** :
```json
{
  "plate": "AB-123-CD",
  "type": "truck",
  "brand": "string",
  "model": "string",
  "year": 2020,
  "capacity": 3000.0,
  "driver_id": "string",
  "transport_company_id": "string"
}
```

## 👥 API Utilisateurs

#### GET `/users/`
**Description** : Liste des utilisateurs
**Query Parameters** :
- `search` : Recherche par nom ou email
- `role` : Filtre par rôle
- `site` : Filtre par site
- `active` : Filtre par statut actif

**Response** :
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "username": "string",
      "email": "string",
      "first_name": "string",
      "last_name": "string",
      "role": "operator",
      "permissions": ["weighing.create", "weighing.read"],
      "site": {
        "id": "string",
        "name": "string"
      },
      "is_active": true,
      "last_login": "2025-01-21T10:30:00Z",
      "created_at": "2025-01-21T10:30:00Z"
    }
  ]
}
```

#### POST `/users/`
**Description** : Création d'un utilisateur
**Body** :
```json
{
  "username": "string",
  "email": "string",
  "password": "string",
  "first_name": "string",
  "last_name": "string",
  "role": "operator",
  "permissions": ["weighing.create"],
  "site_id": "string"
}
```

## 🏢 API Sites

#### GET `/sites/`
**Description** : Liste des sites
**Response** :
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "name": "string",
      "address": "string",
      "city": "string",
      "postal_code": "string",
      "country": "string",
      "contact": {
        "phone": "string",
        "email": "string"
      },
      "settings": {
        "timezone": "Europe/Paris",
        "currency": "EUR",
        "units": "metric"
      },
      "is_active": true,
      "created_at": "2025-01-21T10:30:00Z"
    }
  ]
}
```

## 📊 API Statistiques

#### GET `/statistics/weighing/`
**Description** : Statistiques des pesées
**Query Parameters** :
- `period` : Période (day, week, month, year)
- `date_from` : Date de début
- `date_to` : Date de fin
- `site_id` : Filtre par site

**Response** :
```json
{
  "success": true,
  "data": {
    "summary": {
      "total_weighings": 150,
      "total_weight": 225000.5,
      "average_weight": 1500.0,
      "total_vehicles": 45
    },
    "by_period": [
      {
        "date": "2025-01-21",
        "count": 25,
        "weight": 37500.0
      }
    ],
    "by_product": [
      {
        "product": "Wheat",
        "count": 75,
        "weight": 112500.0,
        "percentage": 50.0
      }
    ],
    "by_vehicle_type": [
      {
        "type": "truck",
        "count": 120,
        "percentage": 80.0
      }
    ]
  }
}
```

## 🔔 API Notifications

#### GET `/notifications/`
**Description** : Liste des notifications
**Query Parameters** :
- `unread_only` : Seulement les non lues
- `type` : Type de notification

**Response** :
```json
{
  "success": true,
  "data": [
    {
      "id": "string",
      "type": "weighing_created",
      "title": "Nouvelle pesée",
      "message": "Une nouvelle pesée a été créée",
      "data": {
        "weighing_id": "string",
        "vehicle_plate": "AB-123-CD"
      },
      "is_read": false,
      "created_at": "2025-01-21T10:30:00Z"
    }
  ]
}
```

#### PUT `/notifications/{id}/read/`
**Description** : Marquer une notification comme lue
**Response** :
```json
{
  "success": true,
  "message": "Notification marquée comme lue"
}
```

## 📤 API Export

#### POST `/export/weighing/`
**Description** : Export des pesées
**Body** :
```json
{
  "format": "pdf",
  "date_from": "2025-01-01",
  "date_to": "2025-01-31",
  "filters": {
    "site_id": "string",
    "product_id": "string",
    "vehicle_id": "string"
  },
  "template": "default",
  "include_details": true
}
```
**Response** :
```json
{
  "success": true,
  "data": {
    "export_id": "string",
    "status": "processing",
    "download_url": "string",
    "expires_at": "2025-01-21T12:30:00Z"
  }
}
```

#### GET `/export/{export_id}/status/`
**Description** : Statut d'un export
**Response** :
```json
{
  "success": true,
  "data": {
    "export_id": "string",
    "status": "completed",
    "download_url": "string",
    "file_size": 1024000,
    "expires_at": "2025-01-21T12:30:00Z"
  }
}
```

## 🚨 Codes d'Erreur

### Codes HTTP Standards

#### 200 OK
**Description** : Requête réussie
```json
{
  "success": true,
  "data": { /* données */ }
}
```

#### 201 Created
**Description** : Ressource créée avec succès
```json
{
  "success": true,
  "data": { /* nouvelle ressource */ },
  "message": "Ressource créée avec succès"
}
```

#### 400 Bad Request
**Description** : Requête invalide
```json
{
  "success": false,
  "error": "Données invalides",
  "details": {
    "field": "error message"
  }
}
```

#### 401 Unauthorized
**Description** : Non authentifié
```json
{
  "success": false,
  "error": "Token d'authentification requis"
}
```

#### 403 Forbidden
**Description** : Accès refusé
```json
{
  "success": false,
  "error": "Permissions insuffisantes"
}
```

#### 404 Not Found
**Description** : Ressource non trouvée
```json
{
  "success": false,
  "error": "Ressource non trouvée"
}
```

#### 422 Unprocessable Entity
**Description** : Erreur de validation
```json
{
  "success": false,
  "error": "Erreur de validation",
  "details": {
    "field": ["error message"]
  }
}
```

#### 429 Too Many Requests
**Description** : Trop de requêtes
```json
{
  "success": false,
  "error": "Limite de taux dépassée",
  "retry_after": 60
}
```

#### 500 Internal Server Error
**Description** : Erreur serveur
```json
{
  "success": false,
  "error": "Erreur interne du serveur"
}
```

### Codes d'Erreur Métier

#### WEIGHING_001
**Description** : Poids invalide
**Message** : "Le poids doit être positif"

#### WEIGHING_002
**Description** : Véhicule non trouvé
**Message** : "Véhicule non trouvé"

#### WEIGHING_003
**Description** : Produit non trouvé
**Message** : "Produit non trouvé"

#### AUTH_001
**Description** : Identifiants incorrects
**Message** : "Nom d'utilisateur ou mot de passe incorrect"

#### AUTH_002
**Description** : Token expiré
**Message** : "Token d'authentification expiré"

#### AUTH_003
**Description** : 2FA requis
**Message** : "Authentification à deux facteurs requise"

#### PERM_001
**Description** : Permission manquante
**Message** : "Permission requise: {permission}"

## 🔄 Pagination

### Format Standard
```json
{
  "success": true,
  "data": [/* éléments */],
  "count": 150,
  "page": 1,
  "pages": 8,
  "page_size": 20,
  "next": "https://api.example.com/endpoint/?page=2",
  "previous": null
}
```

### Paramètres de Pagination
- `page` : Numéro de page (commence à 1)
- `page_size` : Taille de page (max 100)
- `ordering` : Tri des résultats (`field` ou `-field`)

### Exemple d'Utilisation
```http
GET /weighing/pesees/?page=2&page_size=50&ordering=-created_at
```

## 🔍 Filtrage et Recherche

### Paramètres de Recherche
- `search` : Recherche textuelle globale
- `field__icontains` : Recherche insensible à la casse
- `field__exact` : Recherche exacte
- `field__in` : Recherche dans une liste
- `field__range` : Recherche dans une plage
- `field__date` : Recherche par date

### Exemples de Filtrage
```http
# Recherche par plaque de véhicule
GET /weighing/pesees/?vehicle__plate__icontains=AB-123

# Pesées d'une période
GET /weighing/pesees/?created_at__date__gte=2025-01-01&created_at__date__lte=2025-01-31

# Pesées par statut
GET /weighing/pesees/?status__in=completed,pending

# Recherche textuelle
GET /weighing/pesees/?search=wheat
```

## 📝 Formats de Données

### Dates et Heures
- **Format** : ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`)
- **Timezone** : UTC
- **Exemple** : `2025-01-21T10:30:00Z`

### Nombres
- **Décimaux** : Point comme séparateur (`.`)
- **Exemple** : `1234.56`

### Identifiants
- **Format** : UUID v4
- **Exemple** : `550e8400-e29b-41d4-a716-446655440000`

### Codes de Statut
- **Pesées** : `pending`, `completed`, `cancelled`
- **Utilisateurs** : `active`, `inactive`, `suspended`
- **Sites** : `active`, `inactive`

## 🔒 Sécurité

### HTTPS Obligatoire
Toutes les requêtes doivent utiliser HTTPS en production.

### Headers de Sécurité
```http
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000; includeSubDomains
```

### Rate Limiting
- **Authentification** : 5 tentatives par minute
- **API générale** : 1000 requêtes par heure
- **Export** : 10 exports par heure

### Validation des Données
- **Sanitisation** : Tous les inputs sont sanitizés
- **Validation** : Schémas de validation stricts
- **Escape** : Protection contre l'injection

---

*Cette documentation API est maintenue à jour avec chaque modification du backend.*
