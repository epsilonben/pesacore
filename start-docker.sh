#!/bin/bash

echo "🚀 Démarrage de l'environnement Docker pour Pont Bascule..."

# Créer le fichier .env pour le backend s'il n'existe pas
if [ ! -f "backend/.env" ]; then
    echo "📝 Création du fichier .env pour le backend..."
    cat > backend/.env << EOF
# Configuration des emails
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_USE_SSL=False
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
DEFAULT_FROM_EMAIL=noreply@pontbascule.ci

# URL du frontend
FRONTEND_URL=http://localhost:3000

# Configuration de la base de données
DATABASE_URL=postgresql://postgres:postgres@postgres:5432/pont_bascule

# Configuration Redis
REDIS_URL=redis://redis:6379/0

# Configuration Django
DEBUG=True
SECRET_KEY=django-insecure-dev-key-for-docker
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,backend

# Hosts
ALLOWED_HOSTS=localhost,127.0.0.1,0.0.0.0,backend
CORS_ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000

# JWT Settings
SIMPLE_JWT_ACCESS_TOKEN_LIFETIME=15
SIMPLE_JWT_REFRESH_TOKEN_LIFETIME=10080

# Logging
LOG_LEVEL=DEBUG

# Optional: Sentry
SENTRY_DSN=

# Admin bootstrap
ADMIN_EMAIL=admin@pesacore.app
ADMIN_PASSWORD=password
EOF
    echo "✅ Fichier .env créé"
fi

# Arrêter les conteneurs existants
echo "🛑 Arrêt des conteneurs existants..."
docker-compose down

# Construire et démarrer les conteneurs
echo "🔨 Construction et démarrage des conteneurs..."
docker-compose up --build -d

# Attendre que PostgreSQL soit prêt
echo "⏳ Attente que PostgreSQL soit prêt..."
sleep 10

# Appliquer les migrations
echo "🗄️ Application des migrations..."
docker-compose exec backend python manage.py migrate

# Créer un superuser si nécessaire
echo "👤 Création du superuser..."
docker-compose exec backend python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@pesacore.app', 'password')
    print('Superuser créé: admin/password')
else:
    print('Superuser existe déjà')
"

# Charger les données de base
echo "📊 Chargement des données de base..."
docker-compose exec backend python manage.py shell -c "
exec(open('load_basic_data.py').read())
"

echo "✅ Environnement Docker démarré avec succès!"
echo ""
echo "🌐 Services disponibles:"
echo "   - Frontend: http://localhost:3000"
echo "   - Backend API: http://localhost:8000"
echo "   - Admin Django: http://localhost:8000/admin"
echo "   - Grafana: http://localhost:3001"
echo "   - Kibana: http://localhost:5601"
echo ""
echo "🔑 Connexion admin:"
echo "   - Username: admin"
echo "   - Password: password"
echo ""
echo "📋 Commandes utiles:"
echo "   - Voir les logs: docker-compose logs -f"
echo "   - Arrêter: docker-compose down"
echo "   - Redémarrer: docker-compose restart"
