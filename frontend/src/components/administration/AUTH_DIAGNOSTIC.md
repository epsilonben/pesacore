# 🔐 Diagnostic de l'Erreur d'Authentification 401

## 🚨 **Problème Identifié :**

```
AxiosError {message: 'Request failed with status code 401', name: 'AxiosError', code: 'ERR_BAD_REQUEST', ...}
status: 401
statusText: 'Unauthorized'
```

## 🔍 **Analyse de l'Erreur :**

### **1. Code d'Erreur :**
- **401 Unauthorized** : L'utilisateur n'est pas autorisé à accéder à la ressource
- **ERR_BAD_REQUEST** : Erreur de requête malformée

### **2. Endpoint Appelé :**
```
POST https://api.local.ci/api/v1/auth/login/
```

### **3. Configuration Actuelle :**
- **URL de base** : `https://api.local.ci/api/v1`
- **Endpoint de connexion** : `/auth/login/`
- **URL complète** : `https://api.local.ci/api/v1/auth/login/`

## 🧪 **Tests de Diagnostic :**

### **Test 1 : Vérification de l'URL de l'API**
```bash
# Dans la console du navigateur
console.log('URL de base:', import.meta.env.VITE_API_BASE_URL);
console.log('URL complète:', 'https://api.local.ci/api/v1/auth/login/');
```

### **Test 2 : Test de Connectivité**
```bash
# Tester si l'API est accessible
curl -X GET https://api.local.ci/api/v1/health/
curl -X GET https://api.local.ci/api/v1/auth/
```

### **Test 3 : Test de l'Endpoint de Connexion**
```bash
# Tester l'endpoint de connexion avec des données minimales
curl -X POST https://api.local.ci/api/v1/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username":"test","password":"test"}'
```

## 🔧 **Solutions Possibles :**

### **Solution 1 : Vérifier l'URL de l'API**
Le problème peut venir de l'URL `https://api.local.ci` qui n'est peut-être pas accessible.

**Actions :**
1. Vérifier que `api.local.ci` pointe vers la bonne IP
2. Tester la connectivité réseau
3. Vérifier les certificats SSL si HTTPS

### **Solution 2 : Endpoint Incorrect**
L'endpoint `/auth/login/` peut être incorrect.

**Endpoints à tester :**
- `/auth/login/`
- `/auth/signin/`
- `/login/`
- `/signin/`

### **Solution 3 : Format des Données**
Le format des données envoyées peut être incorrect.

**Format attendu :**
```json
{
  "username": "nom_utilisateur",
  "password": "mot_de_passe"
}
```

**Format alternatif possible :**
```json
{
  "email": "email@exemple.com",
  "password": "mot_de_passe"
}
```

### **Solution 4 : Headers Manquants**
Certains headers peuvent être requis.

**Headers à ajouter :**
```typescript
headers: {
  'Content-Type': 'application/json',
  'Accept': 'application/json',
  'User-Agent': 'Pesacore/2.1.0'
}
```

## 🛠️ **Implémentation des Tests :**

### **1. Créer un Composant de Test :**
```typescript
// AuthTestComponent.tsx
const AuthTestComponent = () => {
  const testEndpoints = async () => {
    const endpoints = [
      '/auth/login/',
      '/auth/signin/',
      '/login/',
      '/signin/'
    ];
    
    for (const endpoint of endpoints) {
      try {
        const response = await fetch(`https://api.local.ci/api/v1${endpoint}`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ username: 'test', password: 'test' })
        });
        console.log(`${endpoint}: ${response.status}`);
      } catch (error) {
        console.error(`${endpoint}: Erreur`, error);
      }
    }
  };
  
  return (
    <button onClick={testEndpoints}>
      Tester les Endpoints
    </button>
  );
};
```

### **2. Tester avec Postman/Insomnia :**
- **URL** : `https://api.local.ci/api/v1/auth/login/`
- **Method** : `POST`
- **Headers** : `Content-Type: application/json`
- **Body** : `{"username":"test","password":"test"}`

## 📋 **Checklist de Diagnostic :**

### **✅ Vérifications Réseau :**
- [ ] `api.local.ci` est accessible
- [ ] Port 443 (HTTPS) est ouvert
- [ ] Pas de pare-feu bloquant

### **✅ Vérifications API :**
- [ ] L'API est démarrée
- [ ] L'endpoint `/auth/login/` existe
- [ ] L'API accepte les requêtes POST

### **✅ Vérifications Données :**
- [ ] Format JSON correct
- [ ] Champs requis présents
- [ ] Types de données corrects

### **✅ Vérifications Authentification :**
- [ ] L'utilisateur existe dans la base
- [ ] Le mot de passe est correct
- [ ] L'utilisateur n'est pas bloqué

## 🚀 **Actions Immédiates :**

### **1. Vérifier la Connectivité :**
```bash
ping api.local.ci
telnet api.local.ci 443
```

### **2. Tester l'API :**
```bash
curl -v https://api.local.ci/api/v1/health/
```

### **3. Vérifier les Logs :**
- Logs du serveur API
- Logs du navigateur (Console)
- Logs du réseau (Onglet Network)

### **4. Créer un Fichier .env :**
```bash
# frontend/.env
VITE_API_BASE_URL=https://api.local.ci/api/v1
VITE_APP_URL=http://localhost:3000
```

## 🎯 **Résultat Attendu :**

Après diagnostic et correction :
- ✅ **Connexion réussie** avec des identifiants valides
- ✅ **Token d'accès** reçu et stocké
- ✅ **Redirection** vers la page 2FA
- ✅ **Gestion des erreurs** appropriée

---

**🔍 Le diagnostic de l'erreur 401 est en cours...**

**Vérifiez d'abord la connectivité réseau et l'accessibilité de l'API !** 🚀
