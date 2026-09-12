# 🧪 Tests d'Assignation de Sites

## 📋 Vue d'ensemble

Ce document décrit comment tester le système d'assignation de sites avec gestion des sessions permanentes et temporaires.

## 🚀 Démarrage rapide

### 1. Accéder à la page de test
```
http://localhost:3000/administration/test-assign-site
```

### 2. Tester l'assignation
- Cliquez sur "🧪 Tester l'Assignation de Site"
- Sélectionnez un site et un rôle
- Choisissez le type de session
- Validez l'assignation

## 🔧 Tests techniques

### Test des endpoints API

#### A. Test des sites
```bash
GET https://api.local.ci/api/v1/sites/
```
**Attendu :** Liste des sites disponibles

#### B. Test des rôles
```bash
GET https://api.local.ci/api/v1/auth/roles/
```
**Attendu :** Liste des rôles disponibles

#### C. Test des utilisateurs
```bash
GET https://api.local.ci/api/v1/auth/users/
```
**Attendu :** Liste des utilisateurs

#### D. Test d'assignation
```bash
POST https://api.local.ci/api/v1/auth/users/{userId}/assign-site/
```
**Payload :**
```json
{
  "user_id": "5",
  "site_id": 1,
  "role_id": "admin",
  "session_type": "PERMANENTE"
}
```

**Pour session temporaire :**
```json
{
  "user_id": "5",
  "site_id": 1,
  "role_id": "admin",
  "session_type": "TEMPORAIRE",
  "starts_at": "2025-01-20",
  "ends_at": "2025-02-20"
}
```

## 📱 Interface utilisateur

### Composants testés
1. **AssignSiteModal** - Modal d'assignation
2. **UserDetail** - Page de détail utilisateur
3. **TestAssignSite** - Page de test dédiée

### Fonctionnalités
- ✅ Sélection de site et rôle
- ✅ Choix du type de session
- ✅ Configuration des dates temporaires
- ✅ Validation des données
- ✅ Gestion des erreurs
- ✅ Feedback utilisateur

## 🐛 Dépannage

### Erreurs communes

#### 1. "Données d'assignation invalides (400)"
- Vérifiez que tous les champs requis sont remplis
- Vérifiez le format des dates (YYYY-MM-DD)

#### 2. "Utilisateur a déjà accès (409)"
- L'utilisateur est déjà assigné à ce site avec ce rôle
- Vérifiez les assignations existantes

#### 3. "Utilisateur, site ou rôle non trouvé (404)"
- Vérifiez que l'ID utilisateur existe
- Vérifiez que le site et le rôle existent

#### 4. "Permissions insuffisantes (403)"
- Vérifiez que l'utilisateur connecté a les droits d'assignation

### Logs de débogage

Les logs détaillés sont affichés dans la console du navigateur :
- 🔗 Tentatives d'API
- ✅ Réponses réussies
- ❌ Erreurs détaillées
- 📊 Données échangées

## 🔍 Vérification

### Après une assignation réussie

1. **Vérifiez la console** : Logs de succès
2. **Vérifiez les toasts** : Message de confirmation
3. **Vérifiez la base de données** : Nouvelle assignation
4. **Vérifiez les permissions** : Accès utilisateur au site

### Test des sessions temporaires

1. **Assignez une session temporaire**
2. **Vérifiez la date de fin**
3. **Attendez l'expiration** (ou modifiez la date de fin)
4. **Vérifiez la désactivation automatique**

## 📊 Métriques de test

### Endpoints testés
- [ ] GET /api/v1/sites/
- [ ] GET /api/v1/auth/roles/
- [ ] GET /api/v1/auth/users/
- [ ] POST /api/v1/auth/users/{id}/assign-site/

### Scénarios testés
- [ ] Session permanente
- [ ] Session temporaire avec dates
- [ ] Validation des données
- [ ] Gestion des erreurs
- [ ] Feedback utilisateur

## 🎯 Prochaines étapes

1. **Tests automatisés** : Créer des tests unitaires
2. **Tests d'intégration** : Tester le flux complet
3. **Tests de performance** : Vérifier les temps de réponse
4. **Tests de sécurité** : Vérifier les permissions

## 📞 Support

En cas de problème :
1. Vérifiez les logs de la console
2. Vérifiez les logs du serveur
3. Testez les endpoints individuellement
4. Vérifiez la configuration de l'API
