# Script PowerShell pour démarrer l'environnement Docker

Write-Host "🚀 Démarrage de l'environnement Docker pour Pont Bascule..." -ForegroundColor Green

# Créer le fichier .env pour le backend s'il n'existe pas
if (-not (Test-Path "backend\.env")) {
    Write-Host "📝 Création du fichier .env pour le backend..." -ForegroundColor Yellow
    @"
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
"@ | Out-File -FilePath "backend\.env" -Encoding UTF8
    Write-Host "✅ Fichier .env créé" -ForegroundColor Green
}

# Arrêter les conteneurs existants
Write-Host "🛑 Arrêt des conteneurs existants..." -ForegroundColor Yellow
docker-compose down

# Construire et démarrer les conteneurs
Write-Host "🔨 Construction et démarrage des conteneurs..." -ForegroundColor Yellow
docker-compose up --build -d

# Attendre que PostgreSQL soit prêt
Write-Host "⏳ Attente que PostgreSQL soit prêt..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Appliquer les migrations
Write-Host "🗄️ Application des migrations..." -ForegroundColor Yellow
docker-compose exec backend python manage.py migrate

# Créer un superuser si nécessaire
Write-Host "👤 Création du superuser..." -ForegroundColor Yellow
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@pesacore.app', 'password') if not User.objects.filter(username='admin').exists() else print('Superuser existe déjà')"

# Charger les données de base
Write-Host "📊 Chargement des données de base..." -ForegroundColor Yellow
docker-compose exec backend python manage.py shell -c "exec(open('load_basic_data.py').read())"

Write-Host "✅ Environnement Docker démarré avec succès!" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Services disponibles:" -ForegroundColor Cyan
Write-Host "   - Frontend: http://localhost:3000" -ForegroundColor White
Write-Host "   - Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "   - Admin Django: http://localhost:8000/admin" -ForegroundColor White
Write-Host "   - Grafana: http://localhost:3001" -ForegroundColor White
Write-Host "   - Kibana: http://localhost:5601" -ForegroundColor White
Write-Host ""
Write-Host "🔑 Connexion admin:" -ForegroundColor Cyan
Write-Host "   - Username: admin" -ForegroundColor White
Write-Host "   - Password: password" -ForegroundColor White
Write-Host ""
Write-Host "📋 Commandes utiles:" -ForegroundColor Cyan
Write-Host "   - Voir les logs: docker-compose logs -f" -ForegroundColor White
Write-Host "   - Arrêter: docker-compose down" -ForegroundColor White
Write-Host "   - Redémarrer: docker-compose restart" -ForegroundColor White
