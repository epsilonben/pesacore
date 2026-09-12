# Erreur 404 - Endpoint Users Non Implémenté

## 🚨 **Problème Actuel**

L'endpoint `POST https://api.local.ci/api/v1/auth/users/` retourne une **erreur 404 (Not Found)**.

## 🔍 **Diagnostic**

### **Endpoints Configurés dans l'API**
```typescript
AUTH: {
  USERS: '/auth/users/',        // ✅ Configuré
  LOGIN: '/auth/token/',        // ✅ Configuré  
  REFRESH: '/auth/token/refresh/', // ✅ Configuré
  LOGOUT: '/auth/logout/',      // ✅ Configuré
  ROLES: '/auth/roles/',        // ✅ Configuré (avec fallback temporaire)
}
```

### **Endpoints Utilisés par le Service Users**
- ✅ `GET /auth/users/` - Liste des utilisateurs
- ✅ `POST /auth/users/` - Créer un utilisateur
- ✅ `GET /auth/users/{id}/` - Détails d'un utilisateur
- ✅ `PATCH /auth/users/{id}/` - Mettre à jour un utilisateur
- ✅ `POST /auth/users/{id}/block/` - Bloquer un utilisateur
- ✅ `POST /auth/users/{id}/unblock/` - Débloquer un utilisateur
- ✅ `POST /auth/users/{id}/sites/` - Ajouter un site
- ✅ `DELETE /auth/users/{id}/sites/{siteId}/` - Retirer un site
- ✅ `POST /auth/users/{id}/sessions/` - Créer une session
- ✅ `POST /auth/users/{id}/2fa/` - Configurer la 2FA
- ✅ `GET /auth/users/{id}/audit-logs/` - Logs d'audit
- ✅ `GET /auth/users/search/` - Recherche d'utilisateurs
- ✅ `GET /auth/users/stats/` - Statistiques des utilisateurs

## 🔧 **Solutions Implémentées**

### **1. Correction des Endpoints**
- ✅ **Service users.ts** : Tous les endpoints utilisent maintenant `API_CONFIG.ENDPOINTS.AUTH.USERS`
- ✅ **Configuration centralisée** : Plus de hardcoding d'URLs
- ✅ **Cohérence** : Tous les endpoints suivent le même pattern

### **2. Fallback Temporaire pour les Rôles**
- ✅ **Rôles temporaires** : 4 rôles prédéfinis (ADMIN, SUPERVISEUR, OPERATEUR, LECTEUR)
- ✅ **Interface fonctionnelle** : Le modal de sélection des sites/rôles fonctionne
- ✅ **Migration transparente** : Remplacera automatiquement les vrais rôles une fois l'endpoint implémenté

## 🎯 **Implémentation Backend Requise**

### **Phase 1 : Endpoint Users (Priorité HAUTE)**
```python
# FastAPI - /auth/users/
@router.post("/auth/users/", response_model=UserResponse)
async def create_user(user_data: UserCreate):
    """Créer un nouvel utilisateur"""
    pass

@router.get("/auth/users/", response_model=List[UserResponse])
async def get_users():
    """Récupérer la liste des utilisateurs"""
    pass

@router.get("/auth/users/{user_id}", response_model=UserDetailResponse)
async def get_user(user_id: str):
    """Récupérer les détails d'un utilisateur"""
    pass
```

### **Phase 2 : Endpoint Rôles (Priorité MOYENNE)**
```python
# FastAPI - /auth/roles/
@router.get("/auth/roles/", response_model=List[RoleResponse])
async def get_roles():
    """Récupérer tous les rôles actifs"""
    pass
```

## 🧪 **Test de l'Implémentation**

### **Test avec curl**
```bash
# Tester la création d'utilisateur
curl -X POST "https://api.local.ci/api/v1/auth/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "test.user",
    "email": "test@example.com",
    "name": "Test User",
    "locale": "fr",
    "sites": []
  }'

# Tester la récupération des utilisateurs
curl -X GET "https://api.local.ci/api/v1/auth/users/" \
  -H "Content-Type: application/json"
```

### **Test avec Postman**
- **Method**: POST
- **URL**: `https://api.local.ci/api/v1/auth/users/`
- **Headers**: `Content-Type: application/json`
- **Body**: JSON avec les données utilisateur

## 📝 **Notes Importantes**

### **Avantages de la Configuration Centralisée**
- ✅ **Maintenance facile** : Un seul endroit pour modifier les URLs
- ✅ **Cohérence** : Tous les services utilisent la même configuration
- ✅ **Environnements** : Support automatique dev/staging/prod
- ✅ **Migration** : Changement d'URL transparent pour le frontend

### **Migration des Rôles Temporaires**
- 🔄 **Automatique** : Une fois `/auth/roles/` implémenté, les vrais rôles seront utilisés
- 🔄 **Transparente** : Aucune modification du frontend nécessaire
- 🔄 **Sécurisée** : Suppression du fallback temporaire après validation

## 🆘 **En Cas de Problème Persistant**

1. **Vérifier la configuration backend** :
   - FastAPI routes bien configurées
   - Endpoints `/auth/users/` et `/auth/roles/` existants
   - Permissions d'accès correctes

2. **Vérifier la configuration frontend** :
   - Variable d'environnement `VITE_API_BASE_URL` correcte
   - Configuration `API_CONFIG` à jour
   - Service `users.ts` utilise les bons endpoints

3. **Logs de débogage** :
   - Console frontend pour les erreurs
   - Logs backend pour les erreurs de routing
   - Network tab pour les requêtes HTTP

## 🚀 **Prochaines Étapes**

1. **Implémenter l'endpoint `/auth/users/`** côté backend
2. **Tester la création d'utilisateur** avec Postman/curl
3. **Valider le fonctionnement** du formulaire de création
4. **Implémenter l'endpoint `/auth/roles/`** côté backend
5. **Supprimer le fallback temporaire** des rôles
6. **Tests complets** de la fonctionnalité utilisateur

---

**Statut** : ✅ Frontend corrigé et prêt | ⏳ Backend à implémenter
**Priorité** : 🔴 HAUTE (bloque la création d'utilisateurs)
**Complexité** : 🟡 MOYENNE (endpoints CRUD standard)
