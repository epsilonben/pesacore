# 🐳 Guide Docker - Pont Bascule

Ce guide explique comment utiliser Docker pour démarrer l'environnement de développement Pont Bascule.

## 📋 Prérequis

- [Docker](https://docs.docker.com/get-docker/) installé
- [Docker Compose](https://docs.docker.com/compose/install/) installé
- Au moins 4GB de RAM disponible
- Au moins 10GB d'espace disque libre

## 🚀 Démarrage rapide

### Windows (PowerShell)
```powershell
.\start-docker.ps1
```

### Linux/Mac (Bash)
```bash
chmod +x start-docker.sh
./start-docker.sh
```

### Manuellement
```bash
# 1. Créer le fichier .env pour le backend
cp backend/env.example backend/.env

# 2. Démarrer les conteneurs
docker-compose up --build -d

# 3. Appliquer les migrations
docker-compose exec backend python manage.py migrate

# 4. Créer un superuser
docker-compose exec backend python manage.py createsuperuser

# 5. Charger les données de base
docker-compose exec backend python manage.py shell -c "exec(open('load_basic_data.py').read())"
```

## 🌐 Services disponibles

Une fois démarré, les services suivants sont disponibles :

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Application React |
| **Backend API** | http://localhost:8000 | API Django REST |
| **Admin Django** | http://localhost:8000/admin | Interface d'administration |
| **Grafana** | http://localhost:3001 | Monitoring et visualisation |
| **Kibana** | http://localhost:5601 | Logs et analyse |

## 🔑 Connexions par défaut

### Admin Django
- **Username**: `admin`
- **Password**: `password`

### Base de données PostgreSQL
- **Host**: `localhost:5433`
- **Database**: `pont_bascule`
- **Username**: `postgres`
- **Password**: `postgres`

### Redis
- **Host**: `localhost:6379`

## 📋 Commandes utiles

### Gestion des conteneurs
```bash
# Voir les logs en temps réel
docker-compose logs -f

# Voir les logs d'un service spécifique
docker-compose logs -f backend
docker-compose logs -f frontend

# Arrêter tous les conteneurs
docker-compose down

# Redémarrer un service
docker-compose restart backend

# Reconstruire un service
docker-compose up --build backend
```

### Base de données
```bash
# Accéder à la base de données
docker-compose exec postgres psql -U postgres -d pont_bascule

# Appliquer les migrations
docker-compose exec backend python manage.py migrate

# Créer une migration
docker-compose exec backend python manage.py makemigrations

# Charger des données
docker-compose exec backend python manage.py loaddata data.json
```

### Développement
```bash
# Accéder au shell Django
docker-compose exec backend python manage.py shell

# Lancer les tests
docker-compose exec backend python manage.py test

# Collecter les fichiers statiques
docker-compose exec backend python manage.py collectstatic
```

## 🔧 Configuration

### Variables d'environnement

Le fichier `backend/.env` contient les configurations suivantes :

```env
# Base de données
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/pont_bascule

# Redis
REDIS_URL=redis://redis:6379/0

# Django
DEBUG=True
SECRET_KEY=django-insecure-dev-key-for-docker
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,backend

# CORS
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# Admin
ADMIN_EMAIL=admin@pesacore.app
ADMIN_PASSWORD=password
```

### Ports utilisés

| Port | Service | Description |
|------|---------|-------------|
| 3000 | Frontend | Application React |
| 8000 | Backend | API Django |
| 5433 | PostgreSQL | Base de données |
| 6379 | Redis | Cache et sessions |
| 3001 | Grafana | Monitoring |
| 5601 | Kibana | Logs |
| 9090 | Prometheus | Métriques |

## 🐛 Dépannage

### Problèmes courants

#### 1. Ports déjà utilisés
```bash
# Vérifier les ports utilisés
netstat -tulpn | grep :3000
netstat -tulpn | grep :8000

# Arrêter les services qui utilisent ces ports
sudo lsof -ti:3000 | xargs kill -9
sudo lsof -ti:8000 | xargs kill -9
```

#### 2. Problèmes de permissions Docker
```bash
# Ajouter l'utilisateur au groupe docker
sudo usermod -aG docker $USER

# Redémarrer Docker
sudo systemctl restart docker
```

#### 3. Base de données non accessible
```bash
# Vérifier l'état des conteneurs
docker-compose ps

# Redémarrer PostgreSQL
docker-compose restart postgres

# Vérifier les logs
docker-compose logs postgres
```

#### 4. Migrations en échec
```bash
# Supprimer la base de données et recommencer
docker-compose down -v
docker-compose up -d postgres
docker-compose exec backend python manage.py migrate
```

### Logs détaillés

Pour voir les logs de tous les services :
```bash
docker-compose logs -f --tail=100
```

Pour voir les logs d'un service spécifique :
```bash
docker-compose logs -f backend --tail=50
```

## 🧹 Nettoyage

### Supprimer tous les conteneurs et volumes
```bash
docker-compose down -v
docker system prune -a
```

### Supprimer seulement les volumes
```bash
docker-compose down -v
```

### Supprimer les images non utilisées
```bash
docker image prune -a
```

## 📚 Ressources

- [Documentation Docker](https://docs.docker.com/)
- [Documentation Docker Compose](https://docs.docker.com/compose/)
- [Documentation Django](https://docs.djangoproject.com/)
- [Documentation React](https://reactjs.org/docs/)

## 🤝 Support

Si vous rencontrez des problèmes :

1. Vérifiez les logs : `docker-compose logs -f`
2. Consultez ce guide de dépannage
3. Vérifiez que Docker et Docker Compose sont à jour
4. Assurez-vous d'avoir suffisamment de ressources système
