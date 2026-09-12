# Pesacore - Frontend PWA

Application PWA moderne pour la gestion des ponts bascules de la Pesacore.

## 🚀 Technologies utilisées

- **React 19** avec TypeScript
- **Vite** pour le build et le développement
- **Tailwind CSS** pour le styling
- **React Router** pour la navigation
- **Chart.js** pour les graphiques
- **Axios** pour les appels API
- **PWA** avec service worker et manifest

## 📋 Prérequis

- Node.js 18+ 
- npm ou pnpm
- Navigateur moderne supportant les PWA

## 🛠️ Installation

1. **Cloner le projet**
   ```bash
   git clone <repository-url>
   cd pont-bascule/frontend
   ```

2. **Installer les dépendances**
   ```bash
   npm install
   # ou
   pnpm install
   ```

3. **Configuration de l'environnement**
   ```bash
   cp .env.example .env.local
   ```
   
   Modifier le fichier `.env.local` avec vos paramètres :
   ```env
   VITE_API_BASE_URL=https://api.local.ci/api/v1
   VITE_APP_NAME=Pesacore
   ```

## 🚀 Démarrage

### Développement
```bash
npm run dev
```
L'application sera accessible sur `http://localhost:3000`

### Production
```bash
npm run build
npm run preview
```

## 📱 Fonctionnalités PWA

- **Installation** : L'application peut être installée comme une application native
- **Hors ligne** : Fonctionne même sans connexion internet
- **Notifications** : Support des notifications push
- **Mise à jour automatique** : Mise à jour en arrière-plan

## 🏗️ Structure du projet

```
src/
├── components/          # Composants réutilisables
│   ├── Layout.tsx      # Layout principal avec sidebar
│   └── LoadingSpinner.tsx
├── contexts/           # Contextes React
│   └── AuthContext.tsx # Gestion de l'authentification
├── pages/              # Pages de l'application
│   ├── LoginPage.tsx   # Page de connexion
│   ├── DashboardPage.tsx # Tableau de bord
│   ├── WeighingPage.tsx # Module de pesée
│   └── ...
├── services/           # Services API
│   └── api.ts         # Service principal pour l'API
├── types/              # Types TypeScript
│   └── index.ts       # Définitions des types
├── App.tsx             # Composant principal
├── main.tsx            # Point d'entrée
└── index.css           # Styles Tailwind et personnalisés
```

## 🔐 Authentification

L'application utilise un système d'authentification JWT avec :

- **Connexion** : Username/password
- **2FA** : Authentification à deux facteurs
- **Gestion des sessions** : Suivi des connexions actives
- **Rôles utilisateurs** : OPERATEUR, AGENT_QUALITE, SUPERVISEUR, ADMINISTRATEUR

## 📊 Modules principaux

### 1. Tableau de Bord
- Statistiques en temps réel
- Graphiques des pesées quotidiennes
- Répartition qualité
- Alertes et notifications

### 2. Module de Pesée
- Formulaire en deux étapes
- Lecture en temps réel du poids
- Calcul automatique du poids net
- Historique des pesées récentes

### 3. Contrôle Qualité
- Analyse des échantillons
- Critères de qualité configurables
- Décisions d'acceptation/rejet
- Historique des analyses

### 4. Gestion des Stocks
- Suivi en temps réel
- Alertes de stock faible
- Mouvements d'entrée/sortie
- Rapports de stock

### 5. Gestion des Utilisateurs
- Création et modification de comptes
- Attribution des rôles
- Suivi des connexions
- Gestion des sessions

## 🎨 Design System

### Couleurs
- **Signal Teal** (#13B8A6) : Couleur principale
- **Accent Amber** (#E9A23B) : Couleur d'accent
- **Light Gray** (#F3F6F5) : Arrière-plan
- **Dark Black** (#212121) : Texte principal

### Typographie
- **Poppins** : Titres et éléments importants
- **Roboto** : Corps de texte et interface

### Composants
- Boutons avec variantes (primary, secondary, success, danger, warning)
- Formulaires avec validation
- Cartes avec effets de survol
- Tableaux responsifs
- Modales et notifications

## 🔧 Scripts disponibles

```bash
# Développement
npm run dev              # Démarre le serveur de développement
npm run build            # Build de production
npm run preview          # Prévisualise le build
npm run lint             # Vérification du code
npm run lint:fix         # Correction automatique du code
npm run type-check       # Vérification des types TypeScript
npm run format           # Formatage du code avec Prettier
```

## 🌐 Configuration API

L'application se connecte à l'API Django via le proxy Vite :

```typescript
// vite.config.ts
proxy: {
  '/api': {
    target: 'https://api.local.ci',
    changeOrigin: true,
    secure: false,
    rewrite: (path) => path.replace(/^\/api/, '/api/v1')
  }
}
```

## 📱 Responsive Design

L'application est entièrement responsive avec :
- **Mobile First** : Optimisé pour les petits écrans
- **Tablette** : Adaptation pour les écrans moyens
- **Desktop** : Interface complète pour les grands écrans
- **PWA** : Installation et utilisation comme application native

## 🚀 Déploiement

### Docker
```bash
# Build de l'image
docker build -t pesacore-frontend .

# Exécution
docker run -p 3000:80 pesacore-frontend
```

### Nginx
```bash
# Build de production
npm run build

# Copie des fichiers
cp -r dist/* /var/www/html/

# Configuration Nginx incluse dans le projet
```

## 🧪 Tests

```bash
# Tests unitaires
npm run test

# Tests E2E
npm run test:e2e

# Couverture de code
npm run test:coverage
```

## 📝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add some AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## 🆘 Support

Pour toute question ou problème :
- Créer une issue sur GitHub
- Contacter l'équipe de développement
- Consulter la documentation technique

## 🔄 Mises à jour

L'application se met à jour automatiquement en arrière-plan. Pour forcer une mise à jour :
1. Fermer l'application
2. La rouvrir
3. L'application se mettra à jour automatiquement

---

**Développé avec ❤️ par Pesacore**
