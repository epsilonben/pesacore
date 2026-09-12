# Diagnostic d'Erreur 400 - Bad Request

## 🎉 **Progrès Réalisé !**

### **✅ Endpoints Testés et Résultats :**
1. **POST** `/auth/users/` → ❌ **405 Method Not Allowed**
2. **PUT** `/auth/users/` → ❌ **405 Method Not Allowed**  
3. **POST** `/auth/users/create/` → ❌ **400 Bad Request**

### **🔍 Analyse :**
- ✅ **L'endpoint `/auth/users/create/` existe**
- ✅ **La méthode POST est autorisée**
- ❌ **Les données envoyées sont invalides** (format, validation, champs manquants)

## 🚨 **Nouvelle Erreur : 400 Bad Request**

```
POST https://api.local.ci/api/v1/auth/users/create/ 400 (Bad Request)
```

## 🔍 **Causes Possibles de l'Erreur 400**

### **1. Champs Manquants ou Invalides**
- **Champs obligatoires** non fournis
- **Format de données** incorrect
- **Types de données** incompatibles
- **Validation backend** plus stricte que le frontend

### **2. Structure des Données**
- **Format attendu** différent de ce qui est envoyé
- **Champs supplémentaires** non autorisés
- **Structure des sites** incorrecte
- **Validation des rôles** échouée

### **3. Authentification/Autorisation**
- **Token manquant** ou expiré
- **Permissions insuffisantes** pour créer des utilisateurs
- **Headers manquants** (Content-Type, Authorization)

## 🧪 **Outils de Diagnostic Ajoutés**

### **1. Logs Détaillés dans UserService**
```typescript
console.log('📤 Données envoyées à /auth/users/create/:', {
  userData,
  endpoint: '/auth/users/create/',
  timestamp: new Date().toISOString()
});
```

### **2. Bouton "🔬 Test Min" (Jaune)**
- Teste avec **données minimales valides**
- Identifie le **problème de validation**
- Affiche les **détails de l'erreur 400**

### **3. Amélioration du Bouton "🧪 Test Alt" (Vert)**
- Capture et affiche les **détails de l'erreur 400**
- Log les **données de réponse** du backend

## 🔧 **Tests Recommandés**

### **Étape 1 : Test avec Données Minimales**
1. **Cliquer sur "🔬 Test Min"** (bouton jaune)
2. **Observer la console** pour les détails de l'erreur
3. **Noter les champs** qui échouent à la validation

### **Étape 2 : Analyse des Données Envoyées**
1. **Soumettre le formulaire** de création d'utilisateur
2. **Observer les logs** dans la console :
   ```
   📤 Données envoyées à /auth/users/create/: {
     userData: { ... },
     endpoint: '/auth/users/create/',
     timestamp: '...'
   }
   ```

### **Étape 3 : Vérification des Headers**
1. **Ouvrir l'onglet Network** des outils de développement
2. **Identifier la requête** vers `/auth/users/create/`
3. **Vérifier les headers** envoyés

## 🎯 **Solutions Possibles**

### **Solution 1 : Champs Manquants**
Si le backend attend des champs supplémentaires :
```typescript
// Ajouter les champs manquants
const userDataWithRequiredFields = {
  ...userData,
  password: 'default_password', // Si requis
  is_active: true,              // Si requis
  created_by: 'admin',          // Si requis
  // Autres champs requis...
};
```

### **Solution 2 : Structure des Sites**
Si la structure des sites est incorrecte :
```typescript
// Adapter la structure selon le backend
const adaptedSites = userData.sites.map(site => ({
  site_id: parseInt(site.site_id),
  role_id: parseInt(site.role_id),
  // Autres champs requis...
}));
```

### **Solution 3 : Validation des Données**
Si la validation est plus stricte :
```typescript
// Nettoyer et valider les données avant envoi
const cleanUserData = {
  username: userData.username.trim(),
  name: userData.name.trim(),
  email: userData.email?.trim() || null,
  locale: userData.locale,
  sites: userData.sites.filter(site => site.site_id && site.role_id)
};
```

## 📊 **État Actuel des Tests**

| Test | Statut | Résultat |
|------|--------|----------|
| **POST** `/auth/users/` | ❌ | 405 Method Not Allowed |
| **PUT** `/auth/users/` | ❌ | 405 Method Not Allowed |
| **POST** `/auth/users/create/` | ❌ | 400 Bad Request |
| **Logs détaillés** | ✅ | Implémentés |
| **Bouton Test Min** | ✅ | Disponible |
| **Diagnostic 400** | 🔄 | En cours |

## 🚀 **Prochaines Actions**

### **Immédiat (Frontend)**
1. ✅ **Utiliser "🔬 Test Min"** pour identifier le problème
2. ✅ **Analyser les logs** de création d'utilisateur
3. ✅ **Vérifier la structure** des données envoyées

### **Backend (Développeur)**
1. 🔄 **Vérifier la validation** des données dans `/auth/users/create/`
2. 🔄 **Identifier les champs** manquants ou invalides
3. 🔄 **Tester avec Postman** pour confirmer le format attendu

### **Documentation**
1. 🔄 **Documenter le format** exact attendu par l'endpoint
2. 🔄 **Lister les champs** obligatoires et optionnels
3. 🔄 **Fournir des exemples** de données valides

## 🎊 **Nous sommes très proches !**

L'erreur **400 Bad Request** est un excellent signe ! Cela signifie que :
- ✅ **L'endpoint existe**
- ✅ **La méthode POST est autorisée**
- ✅ **Le backend reçoit la requête**
- 🔧 **Il faut juste corriger le format des données**

**Utilisez le bouton "🔬 Test Min" pour identifier rapidement le problème de validation !** 🚀
