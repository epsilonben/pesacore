# Guide de Diagnostic - Modal Sites & Rôles

## 🚨 Problème Identifié
Le modal pour la sélection des sites et rôles n'affiche aucune liste dans les champs de sélection.

## 🔍 Diagnostic Étape par Étape

### 1. Vérifier la Console du Navigateur
Ouvrez les outils de développement (F12) et regardez la console pour voir :
- Les logs de chargement des données
- Les erreurs éventuelles
- Les données reçues des services

### 2. Utiliser le Composant de Test
Le composant `ServicesTest` a été créé pour diagnostiquer les problèmes :
- Teste individuellement chaque service
- Affiche les erreurs détaillées
- Montre les données reçues

### 3. Vérifier les Endpoints API
Les services tentent d'accéder à :
- **Sites** : `/api/v1/sites/`
- **Rôles** : `/api/v1/roles/`

### 4. Causes Possibles

#### A. Backend non démarré
- Vérifiez que votre API backend est en cours d'exécution
- Testez l'endpoint directement dans le navigateur ou Postman

#### B. Problème d'authentification
- Vérifiez que l'utilisateur est connecté
- Vérifiez les tokens JWT
- Regardez les erreurs 401/403

#### C. Endpoints inexistants
- Vérifiez que les routes `/sites/` et `/roles/` existent dans votre backend
- Vérifiez la configuration des routes

#### D. Problème de CORS
- Vérifiez que le backend autorise les requêtes depuis le frontend
- Regardez les erreurs CORS dans la console

#### E. Données vides
- Vérifiez que votre base de données contient des sites et des rôles
- Vérifiez que les permissions sont correctes

### 5. Solutions

#### Solution 1 : Vérifier le Backend
```bash
# Vérifiez que votre API répond
curl http://localhost:8000/api/v1/sites/
curl http://localhost:8000/api/v1/roles/
```

#### Solution 2 : Vérifier la Base de Données
```sql
-- Vérifiez que vous avez des données
SELECT * FROM sites;
SELECT * FROM roles;
```

#### Solution 3 : Vérifier les Permissions
- Assurez-vous que l'utilisateur connecté a accès aux sites et rôles
- Vérifiez les permissions dans votre système d'authentification

#### Solution 4 : Vérifier la Configuration
- Vérifiez `VITE_API_BASE_URL` dans votre `.env`
- Vérifiez que l'URL pointe vers le bon serveur

### 6. Logs de Débogage

Le composant `CreateUser` affiche maintenant :
- 🔄 Chargement des données initiales
- 📊 Sites chargés : [données]
- 👥 Rôles chargés : [données]
- ✅ Données initiales chargées avec succès
- ❌ Erreur lors du chargement des données

### 7. Test Manuel

1. Ouvrez la page de création d'utilisateur
2. Cliquez sur le bouton "🧪 Test" à côté de "Ajouter un site"
3. Regardez la console et les toasts
4. Utilisez le composant `ServicesTest` pour un diagnostic complet

### 8. Vérifications Finales

- [ ] Backend démarré et accessible
- [ ] Endpoints `/sites/` et `/roles/` existent
- [ ] Base de données contient des données
- [ ] Utilisateur authentifié avec les bonnes permissions
- [ ] Pas d'erreurs CORS
- [ ] Configuration d'API correcte

## 🆘 Si le Problème Persiste

1. **Partagez les logs de la console**
2. **Partagez les erreurs réseau** (onglet Network des outils de développement)
3. **Testez avec le composant `ServicesTest`**
4. **Vérifiez la réponse de l'API** directement

## 📝 Notes

- Le modal affiche maintenant un panneau de debug avec les données disponibles
- Les champs de sélection gèrent les cas où aucune donnée n'est disponible
- Un indicateur de chargement a été ajouté
- Le bouton "Ajouter un site" est désactivé pendant le chargement
