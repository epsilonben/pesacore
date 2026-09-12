# Script PowerShell pour diagnostiquer le système PbSettings

Write-Host "🔍 Diagnostic du système PbSettings" -ForegroundColor Cyan
Write-Host "====================================" -ForegroundColor Cyan

# Vérifier Docker
Write-Host "1. Vérification de Docker..." -ForegroundColor Yellow
try {
    docker info | Out-Null
    Write-Host "   ✅ Docker est en cours d'exécution" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Docker n'est pas en cours d'exécution" -ForegroundColor Red
    exit 1
}

# Vérifier les conteneurs
Write-Host "2. Vérification des conteneurs..." -ForegroundColor Yellow
docker-compose ps

# Vérifier si le serveur web répond
Write-Host "3. Test de connectivité du serveur..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health/" -UseBasicParsing -TimeoutSec 5
    Write-Host "   ✅ Serveur web accessible sur le port 8000" -ForegroundColor Green
} catch {
    Write-Host "   ❌ Serveur web non accessible sur le port 8000" -ForegroundColor Red
    Write-Host "   💡 Essayez: docker-compose up -d" -ForegroundColor Yellow
}

# Tester l'API directement
Write-Host "4. Test de l'API PbSettings..." -ForegroundColor Yellow

# Test GET
Write-Host "   Test GET /api/v1/settings/settings/" -ForegroundColor White
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/settings/settings/" -UseBasicParsing -TimeoutSec 5
    Write-Host "   Status: $($response.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "   Status: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
    Write-Host "   Erreur: $($_.Exception.Message)" -ForegroundColor Red
}

# Test POST bulk-save
Write-Host "   Test POST /api/v1/settings/settings/bulk-save/" -ForegroundColor White
try {
    $body = @{
        settings = @{
            test_setting = @{
                value = "test"
                description = "Paramètre de test"
            }
        }
    } | ConvertTo-Json -Depth 3

    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/settings/settings/bulk-save/" -Method POST -Body $body -ContentType "application/json" -UseBasicParsing -TimeoutSec 5
    Write-Host "   Status: $($response.StatusCode)" -ForegroundColor Green
} catch {
    Write-Host "   Status: $($_.Exception.Response.StatusCode.value__)" -ForegroundColor Red
    Write-Host "   Erreur: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host ""
Write-Host "🎯 Solutions possibles:" -ForegroundColor Cyan
Write-Host "1. Démarrer les services: docker-compose up -d" -ForegroundColor White
Write-Host "2. Appliquer les migrations: ./backend/run_migrations.sh" -ForegroundColor White
Write-Host "3. Redémarrer le serveur: docker-compose restart web" -ForegroundColor White
Write-Host "4. Vérifier les logs: docker-compose logs web" -ForegroundColor White
