# Script de sauvegarde automatique de la base de données Pont Bascule (PowerShell)
Write-Host "💾 Sauvegarde de la base de données Pont Bascule" -ForegroundColor Green
Write-Host "================================================" -ForegroundColor Green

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

# Créer le répertoire de sauvegarde s'il n'existe pas
if (-not (Test-Path "backups")) {
    New-Item -ItemType Directory -Path "backups" | Out-Null
}

# Nom du fichier de sauvegarde avec timestamp
$TIMESTAMP = Get-Date -Format "yyyyMMdd_HHmmss"
$BACKUP_FILE = "backups/pont_bascule_backup_${TIMESTAMP}.sql"

Write-Host "📅 Date de sauvegarde: $(Get-Date)" -ForegroundColor Cyan
Write-Host "📁 Fichier de sauvegarde: $BACKUP_FILE" -ForegroundColor Cyan

# Créer la sauvegarde
Write-Host "🔄 Création de la sauvegarde..." -ForegroundColor Yellow
docker exec backend-db-1 pg_dump -U pont_bascule -d pont_bascule --verbose --clean --no-owner --no-privileges > $BACKUP_FILE

if ($LASTEXITCODE -eq 0) {
    # Compresser la sauvegarde
    Write-Host "🗜️  Compression de la sauvegarde..." -ForegroundColor Yellow
    Compress-Archive -Path $BACKUP_FILE -DestinationPath "${BACKUP_FILE}.zip" -Force
    Remove-Item $BACKUP_FILE
    $BACKUP_FILE = "${BACKUP_FILE}.zip"
    
    # Obtenir la taille du fichier
    $FILE_SIZE = [math]::Round((Get-Item $BACKUP_FILE).Length / 1MB, 2)
    
    Write-Host "✅ Sauvegarde créée avec succès!" -ForegroundColor Green
    Write-Host "📊 Taille du fichier: $FILE_SIZE MB" -ForegroundColor Cyan
    Write-Host "📁 Emplacement: $BACKUP_FILE" -ForegroundColor Cyan
    
    # Garder seulement les 10 dernières sauvegardes
    Write-Host "🧹 Nettoyage des anciennes sauvegardes..." -ForegroundColor Yellow
    $backups = Get-ChildItem "backups/pont_bascule_backup_*.zip" | Sort-Object LastWriteTime -Descending
    if ($backups.Count -gt 10) {
        $backups | Select-Object -Skip 10 | Remove-Item -Force
    }
    
    Write-Host ""
    Write-Host "📋 Sauvegardes disponibles:" -ForegroundColor Cyan
    Get-ChildItem "backups/pont_bascule_backup_*.zip" -ErrorAction SilentlyContinue | Format-Table Name, Length, LastWriteTime
    
} else {
    Write-Host "❌ Erreur lors de la création de la sauvegarde" -ForegroundColor Red
    exit 1
}

Write-Host ""
Write-Host "🎉 Sauvegarde terminée avec succès!" -ForegroundColor Green
Write-Host "💡 Pour restaurer: .\restore_database.ps1 $BACKUP_FILE" -ForegroundColor Yellow
