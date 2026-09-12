# Script de restauration de la base de données Pont Bascule (PowerShell)
Write-Host "🔄 Restauration de la base de données Pont Bascule" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

# Vérifier que nous sommes dans le bon répertoire
if (-not (Test-Path "docker-compose.yml")) {
    Write-Host "❌ Erreur: Ce script doit être exécuté depuis le répertoire backend" -ForegroundColor Red
    exit 1
}

# Vérifier que le conteneur de base de données est en cours d'exécution
if (-not (docker ps | Select-String "backend-db-1")) {
    Write-Host "❌ Erreur: Le conteneur de base de données n'est pas en cours d'exécution" -ForegroundColor Red
    Write-Host "Lancez d'abord: docker-compose up -d db" -ForegroundColor Yellow
    exit 1
}

# Demander le fichier de dump à restaurer
if ($args.Count -eq 0) {
    Write-Host "📁 Fichiers de dump disponibles:" -ForegroundColor Cyan
    Get-ChildItem pont_bascule_dump_*.sql -ErrorAction SilentlyContinue | Format-Table Name, Length, LastWriteTime
    Write-Host ""
    $DUMP_FILE = Read-Host "Entrez le nom du fichier de dump à restaurer"
} else {
    $DUMP_FILE = $args[0]
}

# Vérifier que le fichier existe
if (-not (Test-Path $DUMP_FILE)) {
    Write-Host "❌ Erreur: Le fichier $DUMP_FILE n'existe pas" -ForegroundColor Red
    exit 1
}

Write-Host "📋 Fichier de dump sélectionné: $DUMP_FILE" -ForegroundColor Cyan
$fileSize = (Get-Item $DUMP_FILE).Length
Write-Host "📊 Taille du fichier: $([math]::Round($fileSize / 1MB, 2)) MB" -ForegroundColor Cyan

# Confirmation
$CONFIRM = Read-Host "⚠️  Cette opération va écraser la base de données actuelle. Continuer ? (y/N)"
if ($CONFIRM -notmatch "^[Yy]$") {
    Write-Host "❌ Opération annulée" -ForegroundColor Yellow
    exit 0
}

Write-Host "🔄 Restauration en cours..." -ForegroundColor Yellow

# Restaurer la base de données
Get-Content $DUMP_FILE | docker exec -i backend-db-1 psql -U pont_bascule -d pont_bascule

if ($LASTEXITCODE -eq 0) {
    Write-Host "✅ Restauration terminée avec succès!" -ForegroundColor Green
    Write-Host ""
    Write-Host "🔍 Vérification de la restauration:" -ForegroundColor Cyan
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_tables FROM information_schema.tables WHERE table_schema = 'public';"
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_users FROM accounts_user;"
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_pesees FROM weighing_pesée;"
} else {
    Write-Host "❌ Erreur lors de la restauration" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🎉 Base de données restaurée avec succès!" -ForegroundColor Green
Write-Host "💡 Redémarrez l'application avec: docker-compose restart web" -ForegroundColor Yellow
