# Guide de Test du Composant Frontend UserDetail

## 🎯 **Problème Résolu**

Le composant `UserDetail` du frontend ne pouvait pas afficher la liste des sites assignés pour un utilisateur. Ce problème a été résolu en implémentant une solution complète côté backend.

## ✅ **Solution Implémentée**

### **1. Migration de la Base de Données**
- ✅ Champ `is_default` ajouté à la table `user_site_assignments`
- ✅ Index de performance créé sur `(user_id, is_default)`
- ✅ Migration `0004_add_is_default_to_usersiteassignment` appliquée

### **2. Backend - Modèles et Sérialiseurs**
- ✅ `UserSiteAssignment` : Champ `is_default` avec logique de validation
- ✅ `UserDetailSerializer` : Nouveau sérialiseur retournant les sites assignés avec rôles
- ✅ `UserDetailView` : Vue API utilisant le nouveau sérialiseur

### **3. Frontend - Services et Composants**
- ✅ `userService.assignSiteToUser` : Mise à jour pour inclure le paramètre `isDefault`
- ✅ `UserDetail` : Composant avec logs de débogage pour diagnostiquer l'affichage
- ✅ `AssignSiteModal` : Intégration de la fonctionnalité "site par défaut"

## 🧪 **Tests de Validation**

### **Test Backend Réussi**
```bash
# Créer un utilisateur de test
docker-compose exec web python create_test_user.py

# Tester l'API
docker-compose exec web python test_user_detail_api.py

# Résultat attendu : 2 sites assignés avec rôles et statut défaut
```

### **Données de Test Créées**
- **Utilisateur** : `testuser_detail` (ID: 6)
- **Sites assignés** : 
  - Site de Test (SITE1) - Rôle: OPERATEUR - **Défaut: True**
  - Site 2 (SITE2) - Rôle: ADMIN - **Défaut: False**

## 🔍 **Diagnostic Frontend**

### **Logs de Débogage Ajoutés**
Le composant `UserDetail` contient maintenant des logs détaillés dans la fonction `getFormattedSites()` :

```typescript
const getFormattedSites = () => {
  console.log('🔍 getFormattedSites - user:', user);
  console.log('🔍 getFormattedSites - user.site_roles:', user?.site_roles);
  
  if (!user?.site_roles) {
    console.log('⚠️ Aucun site_roles trouvé');
    return [];
  }
  
  const formatted = user.site_roles.map(siteRole => ({
    id: siteRole.site.id,
    name: siteRole.site.name,
    code: siteRole.site.code,
    role: siteRole.role.label,
    assigned_at: siteRole.created_at
  }));
  
  console.log('✅ Sites formatés:', formatted);
  return formatted;
};
```

### **Structure de Données Attendue**
L'API retourne maintenant :
```json
{
  "data": {
    "id": 6,
    "username": "testuser_detail",
    "full_name": "Utilisateur Test Détail",
    "site_roles": [
      {
        "site": {"id": 3, "name": "Site de Test", "code": "SITE1"},
        "role": {"id": 1, "name": "OPERATEUR", "label": "OPERATEUR"},
        "is_default": true,
        "created_at": "2025-08-24T00:56:52.413678+00:00"
      },
      {
        "site": {"id": 8, "name": "Site 2", "code": "SITE2"},
        "role": {"id": 5, "name": "ADMIN", "label": "ADMIN"},
        "is_default": false,
        "created_at": "2025-08-24T00:56:52.429074+00:00"
      }
    ]
  }
}
```

## 🚀 **Étapes de Test Frontend**

### **1. Accéder au Composant**
- Naviguer vers `/administration/users/{id}` où `{id}` est l'ID de l'utilisateur de test (6)
- Ou utiliser l'utilisateur existant `serge.kablan` qui a aussi des sites assignés

### **2. Vérifier les Logs Console**
- Ouvrir la console du navigateur (F12)
- Recharger la page
- Vérifier les logs de débogage :
  ```
  🔍 getFormattedSites - user: {id: 6, username: "testuser_detail", ...}
  🔍 getFormattedSites - user.site_roles: [{site: {...}, role: {...}, is_default: true}, ...]
  ✅ Sites formatés: [{id: 3, name: "Site de Test", ...}, ...]
  ```

### **3. Vérifier l'Affichage**
- La section "Sites assignés et rôles" doit afficher 2 sites
- Chaque site doit montrer :
  - Nom et code du site
  - Rôle assigné
  - Date d'assignation
  - Indicateur visuel pour le site par défaut

## 🔧 **Résolution des Problèmes**

### **Si les sites ne s'affichent toujours pas :**

1. **Vérifier la Console** : Y a-t-il des erreurs JavaScript ?
2. **Vérifier les Logs** : Les logs de débogage s'affichent-ils ?
3. **Vérifier l'API** : L'appel à `getUserById` réussit-il ?
4. **Vérifier la Structure** : `user.site_roles` contient-il des données ?

### **Si l'API échoue :**
1. **Vérifier l'URL** : L'endpoint `/api/v1/auth/users/{id}/` est-il accessible ?
2. **Vérifier l'Authentification** : L'utilisateur est-il connecté ?
3. **Vérifier les Permissions** : L'utilisateur a-t-il accès à cet endpoint ?

## 📋 **Fichiers Modifiés**

### **Backend**
- `backend/src/administration/models.py` - Ajout du champ `is_default`
- `backend/src/accounts/serializers.py` - Nouveau `UserDetailSerializer`
- `backend/src/accounts/views.py` - Mise à jour de `UserDetailView`
- `backend/src/administration/migrations/0004_add_is_default_to_usersiteassignment.py`

### **Frontend**
- `frontend/src/services/users.ts` - Mise à jour de `assignSiteToUser`
- `frontend/src/components/administration/UserDetail.tsx` - Logs de débogage
- `frontend/src/components/administration/AssignSiteModal.tsx` - Support `isDefault`

## 🎉 **Résultat Attendu**

Le composant `UserDetail` doit maintenant afficher correctement :
- ✅ **Informations utilisateur** (nom, email, statut)
- ✅ **Sites assignés** avec leurs rôles respectifs
- ✅ **Statut "site par défaut"** pour chaque assignation
- ✅ **Bouton d'assignation** fonctionnel avec modal
- ✅ **Gestion des erreurs** et états de chargement

## 🔄 **Prochaines Étapes**

1. **Tester le composant** avec l'utilisateur de test
2. **Vérifier l'affichage** des sites assignés
3. **Tester l'assignation** de nouveaux sites
4. **Vérifier la fonctionnalité** "site par défaut"
5. **Nettoyer les logs** de débogage une fois validé
