# Script PowerShell pour exécuter le SQL de création des permissions de stock

Write-Host "🔍 Exécution du script SQL pour créer les permissions de stock..." -ForegroundColor Cyan

# Vérifier si Docker est en cours d'exécution
$dockerStatus = docker ps --format "table {{.Names}}" | Select-String "postgres"
if (-not $dockerStatus) {
    Write-Host "❌ Docker PostgreSQL n'est pas en cours d'exécution. Démarrage des services..." -ForegroundColor Red
    docker-compose up -d
    Start-Sleep -Seconds 10
}

# Exécuter le script SQL
Write-Host "📝 Exécution du script SQL..." -ForegroundColor Yellow

try {
    # Copier le fichier SQL dans le conteneur et l'exécuter
    docker cp create_stock_permissions.sql $(docker ps --format "{{.Names}}" | Select-String "postgres" | Select-Object -First 1):/tmp/create_stock_permissions.sql
    
    # Exécuter le script SQL
    $result = docker exec $(docker ps --format "{{.Names}}" | Select-String "postgres" | Select-Object -First 1) psql -U postgres -d pont_bascule -f /tmp/create_stock_permissions.sql
    
    Write-Host "✅ Script SQL exécuté avec succès!" -ForegroundColor Green
    Write-Host "📊 Résultats:" -ForegroundColor Cyan
    Write-Host $result -ForegroundColor White
    
} catch {
    Write-Host "❌ Erreur lors de l'exécution du script SQL: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n🔍 Vérification des permissions créées..." -ForegroundColor Cyan

# Vérifier les permissions créées
try {
    $checkResult = docker exec $(docker ps --format "{{.Names}}" | Select-String "postgres" | Select-Object -First 1) psql -U postgres -d pont_bascule -c "SELECT code, name, CASE WHEN rp.id IS NOT NULL THEN 'Assignée' ELSE 'Non assignée' END as status FROM weighing_permission p LEFT JOIN weighing_rolepermission rp ON p.id = rp.permission_id LEFT JOIN weighing_role r ON rp.role_id = r.id AND r.name = 'PLATFORM_SUPER_ADMIN' WHERE p.code LIKE 'stock.%' ORDER BY p.code;"
    
    Write-Host "📋 Permissions de stock:" -ForegroundColor Cyan
    Write-Host $checkResult -ForegroundColor White
    
} catch {
    Write-Host "❌ Erreur lors de la vérification: $($_.Exception.Message)" -ForegroundColor Red
}

Write-Host "`n✅ Processus terminé!" -ForegroundColor Green
