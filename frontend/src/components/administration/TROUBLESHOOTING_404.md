# Guide de Dépannage - Erreur 404 API

## 🔍 Diagnostic de l'Erreur 404

L'erreur 404 "Not Found" indique que l'endpoint de l'API n'est pas trouvé. Voici comment diagnostiquer et résoudre le problème.

## 📋 Checklist de Vérification

### 1. Configuration de l'API
- [ ] Vérifier l'URL de base dans `frontend/src/services/api.ts`
- [ ] S'assurer que `VITE_API_BASE_URL` est correctement définie
- [ ] Contrôler que l'URL suit le format : `https://api.local.ci/api/v1`

### 2. Serveur Backend
- [ ] Le serveur backend est-il démarré ?
- [ ] Le serveur écoute-t-il sur le bon port ?
- [ ] Les endpoints sont-ils correctement implémentés ?

### 3. Endpoints Testés
Les endpoints suivants sont appelés par l'application :

```
GET https://api.local.ci/api/v1/auth/users/
GET https://api.local.ci/api/v1/auth/roles/
GET https://api.local.ci/api/v1/sites/
GET https://api.local.ci/api/v1/health/
```

### 4. Configuration CORS
- [ ] Le serveur backend autorise-t-il les requêtes CORS ?
- [ ] L'origine `http://localhost:5173` est-elle autorisée ?

## 🔧 Solutions Communes

### Solution 1: Vérifier l'URL de Base
```typescript
// Dans frontend/src/services/api.ts
this.baseURL = 'https://api.local.ci/api/v1'; // Vérifier cette URL
```

### Solution 2: Créer un Fichier .env
Créer `frontend/.env` avec :
```
VITE_API_BASE_URL=https://api.local.ci/api/v1
```

### Solution 3: Tester Manuellement les Endpoints
```bash
# Test avec curl
curl -X GET "https://api.local.ci/api/v1/health/" \
  -H "Content-Type: application/json"

curl -X GET "https://api.local.ci/api/v1/auth/users/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

### Solution 4: Vérifier les Logs du Backend
Vérifier les logs du serveur backend pour voir si les requêtes arrivent et quelles sont les erreurs.

## 🚀 Test Rapide

Utiliser le composant `QuickApiTest` intégré dans l'interface pour tester rapidement les endpoints et voir exactement quelle URL génère l'erreur 404.

## 📞 URLs de Débogage

### URLs Construites par l'Application
1. **Base URL**: Vérifiée par `apiService.getBaseURL()`
2. **Users**: `${baseURL}/auth/users/`
3. **Roles**: `${baseURL}/auth/roles/`
4. **Sites**: `${baseURL}/sites/`

### Configuration Actuelle
- **Environment**: `import.meta.env.VITE_API_BASE_URL`
- **Default**: `https://api.local.ci/api/v1`
- **Service**: ApiService utilise cette base URL

## 🔄 Étapes de Résolution

1. **Identifier l'endpoint qui échoue** avec le diagnostic API
2. **Vérifier l'URL complète** dans les logs du navigateur
3. **Tester l'endpoint manuellement** avec curl ou Postman
4. **Vérifier la configuration du backend**
5. **Corriger l'URL ou redémarrer le backend**

## 📝 Logs Utiles

Ouvrir la console du navigateur (F12) et regarder :
- Les requêtes HTTP dans l'onglet Network
- Les messages de console avec les URLs complètes
- Les erreurs spécifiques avec les codes de statut

## ⚠️ Points d'Attention

- Les endpoints doivent se terminer par `/`
- Vérifier les majuscules/minuscules dans les URLs
- S'assurer que le token d'authentification est présent si requis
- Contrôler que le serveur backend supporte les méthodes HTTP utilisées
