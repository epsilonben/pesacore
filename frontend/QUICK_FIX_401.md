# 🚨 RÉSOLUTION RAPIDE - Erreur 401 Login

## ⚡ **Action Immédiate Requise**

Vous avez une erreur 401 lors de la connexion. Voici comment la résoudre **MAINTENANT** :

## 🔧 **Étape 1 : Créer le Fichier .env**

Créez un fichier `.env` dans le dossier `frontend/` avec ce contenu :

```bash
# Configuration de l'API
VITE_API_BASE_URL=https://api.local.ci/api/v1
VITE_API_TIMEOUT=30000

# Configuration de l'application
VITE_APP_URL=http://localhost:3000
```

## 🧪 **Étape 2 : Utiliser le Composant de Diagnostic**

1. **Ouvrez la page de connexion** dans votre navigateur
2. **Le composant de diagnostic** s'affichera automatiquement (en mode développement)
3. **Cliquez sur "Test Connectivité"** pour vérifier l'API
4. **Cliquez sur "Tester Endpoints"** pour diagnostiquer l'authentification

## 🔍 **Étape 3 : Analyser les Résultats**

### **Si "Test Connectivité" échoue :**
- L'API n'est pas accessible
- Vérifiez que `api.local.ci` pointe vers la bonne IP
- Testez : `ping api.local.ci`

### **Si "Tester Endpoints" donne 401 :**
- L'endpoint existe mais l'authentification échoue
- Vérifiez vos identifiants de connexion
- Vérifiez que l'utilisateur n'est pas bloqué

### **Si "Tester Endpoints" donne 404 :**
- L'endpoint n'existe pas
- L'URL de l'API est incorrecte
- Modifiez `VITE_API_BASE_URL` dans le fichier `.env`

## 🚀 **Étape 4 : Redémarrer l'Application**

```bash
# Arrêter le serveur (Ctrl+C)
# Puis redémarrer
npm run dev
```

## 📋 **URLs à Tester**

### **URLs Possibles pour l'API :**
- `https://api.local.ci/api/v1/auth/login/` ← **Actuelle**
- `https://api.local.ci/api/v1/login/`
- `https://api.local.ci/api/v1/auth/signin/`
- `https://api.local.ci/api/v1/signin/`

### **Test avec curl :**
```bash
# Test de connectivité
curl -v https://api.local.ci/api/v1/health/

# Test de connexion
curl -X POST https://api.local.ci/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test"}'
```

## 🎯 **Résultats Attendus**

Après correction :
- ✅ **Test Connectivité** : Succès
- ✅ **Tester Endpoints** : Status 200 ou 401 (mais pas 404)
- ✅ **Connexion** : Fonctionne avec identifiants valides

## 🆘 **Si le Problème Persiste**

1. **Vérifiez les logs** de la console du navigateur
2. **Vérifiez les logs** du serveur backend
3. **Testez la connectivité réseau** vers `api.local.ci`
4. **Vérifiez la configuration** du serveur web (nginx/apache)

## 📞 **Support Immédiat**

- **Console du navigateur** : F12 → Console
- **Onglet Network** : F12 → Network (voir les requêtes HTTP)
- **Composant de diagnostic** : Utilisez les boutons de test

---

**🎯 Suivez ces étapes dans l'ordre pour résoudre l'erreur 401 !**

**Le composant de diagnostic vous donnera toutes les informations nécessaires !** 🔍
