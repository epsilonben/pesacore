# Pesacore

Plateforme commerciale de gestion de ponts bascule.

Application PWA moderne pour la gestion des ponts bascules de la Pesacore.

## 📋 Table des matières

- [Fonctionnalités](#-fonctionnalités)
- [Architecture](#-architecture)
- [Prérequis](#-prérequis)
- [Installation](#-installation)
- [Déploiement](#-déploiement)
- [Configuration](#-configuration)
- [Monitoring](#-monitoring)
- [CI/CD](#cicd)
- [Sécurité](#-sécurité)
- [Support](#-support)

## ✨ Fonctionnalités

- **🔐 Authentification sécurisée** avec 2FA
- **⚖️ Gestion des pesées** en temps réel
- **🔬 Contrôle qualité** automatisé
- **📊 Tableau de bord** avec métriques en temps réel
- **📱 PWA** avec support hors ligne
- **👥 Gestion des utilisateurs** et rôles
- **📈 Rapports et statistiques** avancés
- **🔔 Notifications** en temps réel

## 🏗️ Architecture

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │   Nginx Proxy   │    │   Backend API   │
│   React + PWA   │◄──►│   + SSL         │◄──►│   Django        │
│   (Port 3000)   │    │   (Port 80/443) │    │   (External)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Redis Cache   │    │   PostgreSQL    │    │   Monitoring    │
│   (Port 6379)   │    │   (Port 5432)   │    │   Stack         │
└─────────────────┘    └─────────────────┘    └─────────────────┘
```

## 📋 Prérequis

- **Docker** 20.10+
- **Docker Compose** 2.0+
- **Node.js** 18+ (pour le développement)
- **Git** 2.30+
- **4GB RAM** minimum
- **10GB** espace disque

## 🚀 Installation

### 1. Cloner le projet

```bash
git clone https://github.com/your-org/pont-bascule.git
cd pont-bascule
```

### 2. Configuration des variables d'environnement

```bash
# Copier le fichier d'exemple
cp frontend/.env.example frontend/.env

# Éditer les variables
nano frontend/.env
```

Variables principales :
```env
NODE_ENV=production
VITE_API_BASE_URL=https://api.local.ci/api/v1
VITE_APP_TITLE=Pesacore
VITE_APP_VERSION=2.1.0
```

### 3. Démarrage rapide avec Docker

```bash
# Démarrer tous les services
docker-compose up -d

# Vérifier le statut
docker-compose ps

# Voir les logs
docker-compose logs -f frontend
```

## 🚀 Déploiement

### Déploiement automatique

```bash
# Déploiement en staging
./scripts/deploy.sh staging

# Déploiement en production
./scripts/deploy.sh production
```

### Déploiement manuel

```bash
# 1. Construire l'image
cd frontend
docker build -t pesacore-frontend:latest .

# 2. Démarrer les services
cd ..
docker-compose up -d

# 3. Vérifier la santé
./scripts/health-check.sh
```

## ⚙️ Configuration

### Configuration Nginx

Le fichier `nginx/nginx.conf` configure :
- **SSL/TLS** avec certificats
- **Rate limiting** pour l'API
- **Compression gzip**
- **Headers de sécurité**
- **Proxy vers l'API backend**

### Configuration Frontend

Le fichier `frontend/nginx.conf` configure :
- **Routing SPA** (Single Page Application)
- **Cache des assets statiques**
- **Proxy API** vers le backend
- **Headers PWA**

### Variables d'environnement

| Variable | Description | Défaut |
|----------|-------------|---------|
| `NODE_ENV` | Environnement | `production` |
| `VITE_API_BASE_URL` | URL de l'API backend | `https://api.local.ci/api/v1` |
| `VITE_APP_TITLE` | Titre de l'application | `Pesacore` |
| `VITE_APP_VERSION` | Version de l'application | `2.1.0` |

## 📊 Monitoring

### Métriques disponibles

- **Prometheus** : Métriques système et application
- **Grafana** : Dashboards de visualisation
- **ELK Stack** : Agrégation et analyse des logs
- **Health checks** : Endpoints de santé

### Accès aux outils

| Service | Port | URL | Credentials |
|---------|------|-----|-------------|
| **Frontend** | 3000 | http://localhost:3000 | - |
| **Grafana** | 3001 | http://localhost:3001 | admin/admin |
| **Prometheus** | 9090 | http://localhost:9090 | - |
| **Kibana** | 5601 | http://localhost:5601 | - |

### Vérification de santé

```bash
# Vérification basique
./scripts/health-check.sh

# Vérification détaillée
./scripts/health-check.sh detailed
```

## 🔄 CI/CD

### Pipeline GitHub Actions

Le workflow `.github/workflows/ci-cd.yml` inclut :

1. **Quality Assurance**
   - Linting et formatage
   - Vérification des types TypeScript
   - Tests unitaires avec couverture

2. **Security Analysis**
   - Scan Trivy pour vulnérabilités
   - Audit npm
   - Scan Snyk

3. **Build & Test**
   - Construction Docker
   - Tests de conteneur
   - Push vers registry

4. **Deployment**
   - Déploiement automatique staging
   - Déploiement production après merge
   - Tests de santé post-déploiement

5. **Performance Testing**
   - Tests Lighthouse CI
   - Métriques de performance

### Secrets GitHub requis

```bash
# Environnements
STAGING_HOST=your-staging-server
STAGING_USER=deploy-user
STAGING_SSH_KEY=your-ssh-key

PRODUCTION_HOST=your-production-server
PRODUCTION_USER=deploy-user
PRODUCTION_SSH_KEY=your-ssh-key

# Sécurité
SNYK_TOKEN=your-snyk-token
LHCI_GITHUB_APP_TOKEN=your-lighthouse-token

# Notifications
SLACK_WEBHOOK_URL=your-slack-webhook
```

## 🔒 Sécurité

### Headers de sécurité

- **X-Frame-Options** : Protection contre le clickjacking
- **X-XSS-Protection** : Protection XSS
- **X-Content-Type-Options** : Protection MIME sniffing
- **Strict-Transport-Security** : Force HTTPS
- **Content-Security-Policy** : Politique de sécurité du contenu

### Rate Limiting

- **API** : 10 requêtes/seconde
- **Login** : 5 tentatives/minute
- **Général** : 30 requêtes/seconde

### Authentification

- **JWT tokens** avec expiration
- **2FA** obligatoire pour les administrateurs
- **Sessions** avec timeout automatique
- **Logs d'audit** complets

## 🛠️ Développement

### Structure du projet

```
frontend/
├── src/
│   ├── components/     # Composants réutilisables
│   ├── pages/         # Pages de l'application
│   ├── services/      # Services API et métiers
│   ├── contexts/      # Contextes React
│   ├── hooks/         # Hooks personnalisés
│   ├── types/         # Types TypeScript
│   └── utils/         # Utilitaires
├── public/            # Assets publics
├── Dockerfile         # Image Docker
└── nginx.conf         # Configuration Nginx
```

### Scripts disponibles

```bash
# Développement
npm run dev          # Démarrage serveur de développement
npm run build        # Build de production
npm run preview      # Prévisualisation du build

# Qualité
npm run lint         # Vérification ESLint
npm run lint:fix     # Correction automatique
npm run type-check   # Vérification TypeScript
npm run format       # Formatage Prettier
npm run test         # Tests unitaires

# Docker
docker-compose up -d # Démarrage services
docker-compose down  # Arrêt services
docker-compose logs  # Consultation logs
```

## 📚 Documentation

### API Documentation

- **Swagger UI** : http://localhost:3000/api/docs
- **OpenAPI Spec** : http://localhost:3000/api/openapi.json

### Guides utilisateur

- [Guide d'utilisation](docs/user-guide.md)
- [Guide administrateur](docs/admin-guide.md)
- [Guide développeur](docs/developer-guide.md)

## 🆘 Support

### Problèmes courants

1. **Port déjà utilisé**
   ```bash
   # Vérifier les ports utilisés
   netstat -tuln | grep :3000
   
   # Arrêter le processus
   sudo lsof -ti:3000 | xargs kill -9
   ```

2. **Conteneur ne démarre pas**
   ```bash
   # Vérifier les logs
   docker-compose logs frontend
   
   # Reconstruire l'image
   docker-compose build --no-cache frontend
   ```

3. **Problèmes de connectivité API**
   ```bash
   # Tester la connectivité
   curl -v https://api.local.ci/api/v1/health
   
   # Vérifier la configuration proxy
   docker-compose exec frontend nginx -t
   ```

### Contact

- **Email** : support@pesacore.app
- **Slack** : #pont-bascule-support
- **Issues** : [GitHub Issues](https://github.com/your-org/pont-bascule/issues)

## 📄 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

## 🤝 Contribution

Les contributions sont les bienvenues ! Voir le guide de contribution dans [CONTRIBUTING.md](CONTRIBUTING.md).

---

**Version** : 2.1.0  
**Dernière mise à jour** : 2025-01-30  
**Maintenu par** : Équipe Pesacore
