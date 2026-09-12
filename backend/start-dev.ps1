# Script pour démarrer PostgreSQL et tester les endpoints tenant-users

Write-Host "Demarrage de PostgreSQL avec Docker..." -ForegroundColor Green

# Démarrer PostgreSQL
docker-compose up -d postgres

Write-Host "Attente du demarrage de PostgreSQL (10 secondes)..." -ForegroundColor Yellow
Start-Sleep -Seconds 10

Write-Host "Demarrage du serveur Django..." -ForegroundColor Green

# Démarrer le serveur Django en arrière-plan
$job = Start-Job -ScriptBlock {
    Set-Location "D:\workspace\missions\pont bascule\backend"
    python manage.py runserver 8000
}

Write-Host "Attente du demarrage du serveur Django (15 secondes)..." -ForegroundColor Yellow
Start-Sleep -Seconds 15

Write-Host "Test des endpoints tenant-users..." -ForegroundColor Green

# Test 1: Health check
Write-Host "`n1. Test du health check..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/health/" -Method GET
    Write-Host "   Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Health check accessible" -ForegroundColor Green
} catch {
    Write-Host "   Erreur health check: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 2: Endpoint tenant-users principal
Write-Host "`n2. Test de l'endpoint tenant-users principal..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/platform/tenant-users/" -Method GET
    Write-Host "   Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Endpoint tenant-users accessible" -ForegroundColor Green
} catch {
    Write-Host "   Erreur tenant-users: $($_.Exception.Message)" -ForegroundColor Red
}

# Test 3: Endpoint available-users
Write-Host "`n3. Test de l'endpoint available-users..." -ForegroundColor Cyan
try {
    $response = Invoke-WebRequest -Uri "http://localhost:8000/api/v1/platform/tenant-users/available-users/?tenant_id=1" -Method GET
    Write-Host "   Status: $($response.StatusCode)" -ForegroundColor Green
    Write-Host "   Endpoint available-users accessible" -ForegroundColor Green
    Write-Host "   Reponse: $($response.Content)" -ForegroundColor Gray
} catch {
    Write-Host "   Erreur available-users: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`nArret du serveur Django..." -ForegroundColor Yellow
Stop-Job $job
Remove-Job $job

Write-Host "Arret de PostgreSQL..." -ForegroundColor Yellow
docker-compose down

Write-Host "Test termine!" -ForegroundColor Green
