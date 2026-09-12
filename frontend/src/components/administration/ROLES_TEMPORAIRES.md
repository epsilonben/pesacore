# Rôles Temporaires - Documentation

## 🚨 Situation Actuelle

L'endpoint `/api/v1/auth/roles/` n'est **pas encore implémenté** côté backend, ce qui cause l'erreur 404.

## ✅ Solution Temporaire Implémentée

Un système de **fallback** a été mis en place dans `userService.getRoles()` qui fournit des rôles prédéfinis temporaires :

### Rôles Disponibles Temporairement

1. **ADMIN** - Accès complet au système
2. **SUPERVISEUR** - Gestion des opérations et supervision  
3. **OPERATEUR** - Opérations quotidiennes
4. **LECTEUR** - Accès en lecture seule

## 🔧 Implémentation Backend Requise

### 1. Modèle de Données (PostgreSQL)

```sql
CREATE TABLE roles (
  id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  key TEXT UNIQUE NOT NULL, -- ADMIN, SUPERVISEUR, OPERATEUR, LECTEUR
  label TEXT NOT NULL, -- Nom affiché
  description TEXT, -- Description du rôle
  permissions TEXT[], -- Liste des permissions
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMPTZ DEFAULT now(),
  updated_at TIMESTAMPTZ DEFAULT now()
);

-- Index pour les performances
CREATE INDEX idx_roles_key ON roles(key);
CREATE INDEX idx_roles_active ON roles(is_active);
```

### 2. Endpoint FastAPI

```python
from fastapi import APIRouter, Depends, HTTPException
from typing import List
from pydantic import BaseModel

router = APIRouter(prefix="/auth", tags=["Authentication"])

class RoleResponse(BaseModel):
    id: str
    key: str
    label: str
    description: str
    permissions: List[str]
    is_active: bool
    created_at: str
    updated_at: str

@router.get("/roles/", response_model=List[RoleResponse])
async def get_roles():
    """Récupérer tous les rôles actifs"""
    # Logique de récupération depuis la base de données
    pass
```

### 3. Données Initiales

```sql
INSERT INTO roles (key, label, description, permissions) VALUES
('ADMIN', 'Administrateur', 'Accès complet au système', ARRAY['*']),
('SUPERVISEUR', 'Superviseur', 'Gestion des opérations et supervision', ARRAY['read', 'write', 'supervise']),
('OPERATEUR', 'Opérateur', 'Opérations quotidiennes', ARRAY['read', 'write']),
('LECTEUR', 'Lecteur', 'Accès en lecture seule', ARRAY['read']);
```

## 🎯 Étapes de Migration

### Phase 1 : Backend (Maintenant)
1. Créer la table `roles` dans PostgreSQL
2. Implémenter l'endpoint `/api/v1/auth/roles/`
3. Tester avec Postman/curl

### Phase 2 : Frontend (Après implémentation backend)
1. Supprimer le fallback temporaire
2. Tester la connexion au vrai endpoint
3. Valider que les données correspondent

### Phase 3 : Production
1. Supprimer le code temporaire
2. Ajouter la gestion d'erreur appropriée
3. Documenter les permissions par rôle

## 🔍 Test de l'Implémentation

### Test avec curl
```bash
# Tester l'endpoint des rôles
curl -X GET "https://api.local.ci/api/v1/auth/roles/" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json"
```

### Test avec Postman
- **Method**: GET
- **URL**: `https://api.local.ci/api/v1/auth/roles/`
- **Headers**: `Authorization: Bearer YOUR_TOKEN`

## 📝 Notes Importantes

- **Les rôles temporaires sont fonctionnels** et permettent le développement du frontend
- **L'erreur 404 disparaîtra** une fois l'endpoint backend implémenté
- **Les permissions** sont actuellement simplifiées et devront être étendues
- **La migration** sera transparente pour l'utilisateur final

## 🆘 En Cas de Problème

1. Vérifier que la table `roles` existe dans PostgreSQL
2. Vérifier que l'endpoint `/auth/roles/` est bien routé dans FastAPI
3. Vérifier les permissions d'accès à l'endpoint
4. Consulter les logs du backend pour identifier l'erreur exacte

## 🔄 Mise à Jour du Frontend

Une fois l'endpoint backend implémenté, le frontend utilisera automatiquement les vrais rôles sans modification du code.
