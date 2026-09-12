# 🌍 Configuration de l'Environnement - Pesacore

## 📋 **Vue d'Ensemble**

Ce document explique comment configurer l'environnement pour l'application Pesacore, en particulier pour résoudre les erreurs d'authentification 401.

## 🚨 **Problème Actuel : Erreur 401**

```
AxiosError {message: 'Request failed with status code 401', name: 'AxiosError', code: 'ERR_BAD_REQUEST', ...}
status: 401
statusText: 'Unauthorized'
```

## 🔧 **Solution : Configuration de l'Environnement**

### **1. Créer le Fichier .env**

Créez un fichier `.env` dans le dossier `frontend/` avec le contenu suivant :

```bash
# Configuration de l'API
VITE_API_BASE_URL=https://api.local.ci/api/v1
VITE_API_TIMEOUT=30000

# Configuration de l'application
VITE_APP_TITLE=Pesacore
VITE_APP_VERSION=2.1.0
VITE_APP_URL=http://localhost:3000

# Configuration Email (optionnel)
VITE_EMAIL_USER=
VITE_EMAIL_PASS=
VITE_EMAIL_FROM=noreply@pontbascule.com

# Configuration de développement
VITE_DEV_SERVER_PORT=3000
VITE_DEV_SERVER_HOST=localhost

# Configuration de sécurité
VITE_ENABLE_HTTPS=true
VITE_ENABLE_HSTS=true
```

### **2. Variables d'Environnement Clés**

#### **VITE_API_BASE_URL** (Obligatoire)
- **Valeur par défaut** : `https://api.local.ci/api/v1`
- **Description** : URL de base de l'API backend
- **Format** : `https://domaine:port/chemin/version`

#### **VITE_APP_URL** (Obligatoire)
- **Valeur par défaut** : `http://localhost:3000`
- **Description** : URL de l'application frontend
- **Utilisation** : Pour les redirections et liens internes

#### **VITE_API_TIMEOUT** (Optionnel)
- **Valeur par défaut** : `30000` (30 secondes)
- **Description** : Timeout des requêtes API
- **Format** : Nombre en millisecondes

## 🧪 **Test de la Configuration**

### **1. Composant de Diagnostic**

Un composant de diagnostic a été créé pour tester la configuration :

```typescript
// Import dans n'importe quelle page
import AuthTestComponent from '../components/administration/AuthTestComponent';

// Utilisation
<AuthTestComponent />
```

### **2. Tests Disponibles**

- **Test de Connectivité** : Vérifie l'accessibilité de l'API
- **Test des Endpoints** : Teste tous les endpoints d'authentification
- **Diagnostic des Erreurs** : Analyse les codes de statut HTTP

### **3. Utilisation du Composant**

1. Ouvrir la page où le composant est affiché
2. Cliquer sur "Test Connectivité"
3. Analyser les résultats
4. Cliquer sur "Tester Endpoints" si nécessaire

## 🔍 **Diagnostic des Problèmes**

### **Problème 1 : API Non Accessible**

**Symptômes :**
- Erreur de réseau
- Timeout des requêtes
- Impossible de joindre l'API

**Solutions :**
```bash
# Vérifier la connectivité
ping api.local.ci
telnet api.local.ci 443

# Tester l'API
curl -v https://api.local.ci/api/v1/health/
```

### **Problème 2 : Endpoint Incorrect**

**Symptômes :**
- Erreur 404 (Not Found)
- Erreur 405 (Method Not Allowed)
- Endpoint inexistant

**Solutions :**
1. Vérifier la documentation de l'API
2. Tester différents endpoints
3. Consulter les logs du serveur

### **Problème 3 : Authentification Échoue**

**Symptômes :**
- Erreur 401 (Unauthorized)
- Identifiants rejetés
- Utilisateur non autorisé

**Solutions :**
1. Vérifier les identifiants dans la base
2. Vérifier que l'utilisateur est actif
3. Vérifier les permissions

## 🚀 **Étapes de Configuration**

### **Étape 1 : Création du Fichier .env**
```bash
# Dans le dossier frontend/
touch .env
```

### **Étape 2 : Configuration des Variables**
```bash
# Éditer le fichier .env
nano .env
# ou
code .env
```

### **Étape 3 : Redémarrage de l'Application**
```bash
# Arrêter le serveur de développement
Ctrl + C

# Redémarrer
npm run dev
# ou
yarn dev
```

### **Étape 4 : Test de la Configuration**
1. Ouvrir l'application
2. Utiliser le composant de diagnostic
3. Vérifier les logs de la console

## 📊 **Vérification de la Configuration**

### **1. Dans la Console du Navigateur**
```javascript
// Vérifier les variables d'environnement
console.log('API Base URL:', import.meta.env.VITE_API_BASE_URL);
console.log('App URL:', import.meta.env.VITE_APP_URL);
console.log('Mode:', import.meta.env.MODE);
```

### **2. Dans le Composant de Diagnostic**
- **Connectivité** : ✅ ou ❌
- **Endpoints** : Codes de statut HTTP
- **Erreurs** : Messages d'erreur détaillés

### **3. Dans les Logs de l'Application**
```bash
# Logs de démarrage
🔧 Configuration chargée
🌐 API Base URL: https://api.local.ci/api/v1
📱 App URL: http://localhost:3000
```

## 🔒 **Sécurité et Bonnes Pratiques**

### **1. Variables Sensibles**
- **Ne jamais** commiter le fichier `.env` dans Git
- **Utiliser** des variables d'environnement pour les secrets
- **Valider** les valeurs avant utilisation

### **2. Configuration par Environnement**
```bash
# Développement
.env.development

# Production
.env.production

# Local (ignoré par Git)
.env.local
```

### **3. Validation de la Configuration**
```typescript
// Vérifier que les variables requises sont présentes
if (!import.meta.env.VITE_API_BASE_URL) {
  throw new Error('VITE_API_BASE_URL est requis');
}
```

## 📋 **Checklist de Configuration**

### **✅ Fichier .env Créé**
- [ ] Fichier `.env` existe dans `frontend/`
- [ ] Variables d'environnement configurées
- [ ] Valeurs correctes pour votre environnement

### **✅ Application Redémarrée**
- [ ] Serveur de développement arrêté
- [ ] Application redémarrée
- [ ] Variables d'environnement chargées

### **✅ Tests de Diagnostic**
- [ ] Composant de diagnostic affiché
- [ ] Test de connectivité réussi
- [ ] Endpoints d'authentification testés

### **✅ Authentification Fonctionnelle**
- [ ] Connexion réussie avec identifiants valides
- [ ] Token d'accès reçu
- [ ] Redirection vers la page 2FA

## 🆘 **Dépannage**

### **Si la Configuration ne Fonctionne pas :**

1. **Vérifier le Fichier .env**
   - Syntaxe correcte
   - Pas d'espaces autour des `=`
   - Pas de guillemets inutiles

2. **Vérifier le Redémarrage**
   - Application complètement arrêtée
   - Serveur redémarré
   - Cache du navigateur vidé

3. **Vérifier les Variables**
   - Noms corrects (commençant par `VITE_`)
   - Valeurs accessibles
   - Pas de caractères spéciaux

4. **Consulter la Documentation**
   - README de l'API
   - Logs du serveur backend
   - Console du navigateur

## 📞 **Support**

### **En Cas de Problème :**

1. **Vérifier les Logs** : Console du navigateur et terminal
2. **Utiliser le Diagnostic** : Composant `AuthTestComponent`
3. **Tester la Connectivité** : Commandes curl et ping
4. **Consulter la Documentation** : Ce fichier et les autres README

---

**🎯 Configuration de l'environnement terminée !**

**L'erreur 401 devrait maintenant être résolue !** 🚀

**Utilisez le composant de diagnostic pour vérifier la configuration !** 🔍
