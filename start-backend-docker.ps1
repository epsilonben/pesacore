# Script PowerShell pour démarrer seulement le backend avec Docker

Write-Host "🚀 Démarrage du backend Pont Bascule avec Docker..." -ForegroundColor Green

# Se déplacer vers le répertoire racine
Set-Location ".."

# Arrêter les conteneurs existants
Write-Host "🛑 Arrêt des conteneurs existants..." -ForegroundColor Yellow
docker-compose down

# Démarrer seulement les services essentiels
Write-Host "🔨 Démarrage des services essentiels..." -ForegroundColor Yellow
docker-compose up -d postgres redis

# Attendre que PostgreSQL soit prêt
Write-Host "⏳ Attente que PostgreSQL soit prêt..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

# Démarrer le backend
Write-Host "🐍 Démarrage du backend Django..." -ForegroundColor Yellow
docker-compose up -d backend

# Attendre que le backend soit prêt
Write-Host "⏳ Attente que le backend soit prêt..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

# Appliquer les migrations
Write-Host "🗄️ Application des migrations..." -ForegroundColor Yellow
docker-compose exec backend python manage.py migrate

# Créer un superuser si nécessaire
Write-Host "👤 Création du superuser..." -ForegroundColor Yellow
docker-compose exec backend python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@pesacore.app', 'password') if not User.objects.filter(username='admin').exists() else print('Superuser existe déjà')"

Write-Host "✅ Backend démarré avec succès!" -ForegroundColor Green
Write-Host ""
Write-Host "🌐 Services disponibles:" -ForegroundColor Cyan
Write-Host "   - Backend API: http://localhost:8000" -ForegroundColor White
Write-Host "   - Admin Django: http://localhost:8000/admin" -ForegroundColor White
Write-Host ""
Write-Host "🔑 Connexion admin:" -ForegroundColor Cyan
Write-Host "   - Username: admin" -ForegroundColor White
Write-Host "   - Password: password" -ForegroundColor White
Write-Host ""
Write-Host "📋 Commandes utiles:" -ForegroundColor Cyan
Write-Host "   - Voir les logs: docker-compose logs -f backend" -ForegroundColor White
Write-Host "   - Arrêter: docker-compose down" -ForegroundColor White
Write-Host "   - Redémarrer: docker-compose restart backend" -ForegroundColor White
