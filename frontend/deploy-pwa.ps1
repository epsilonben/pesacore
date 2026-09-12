# Script de déploiement PWA pour la production (PowerShell)
Write-Host "🚀 Déploiement PWA - Pesacore" -ForegroundColor Green
Write-Host "======================================" -ForegroundColor Green

# Vérifier que nous sommes dans le bon répertoire
if (-not (Test-Path "package.json")) {
    Write-Host "❌ Erreur: Ce script doit être exécuté depuis le répertoire frontend" -ForegroundColor Red
    exit 1
}

# Nettoyer les builds précédentes
Write-Host "🧹 Nettoyage des builds précédentes..." -ForegroundColor Yellow
if (Test-Path "dist") { Remove-Item -Recurse -Force "dist" }
if (Test-Path "node_modules\.vite") { Remove-Item -Recurse -Force "node_modules\.vite" }

# Installer les dépendances
Write-Host "📦 Installation des dépendances..." -ForegroundColor Yellow
npm ci

# Build PWA
Write-Host "🔨 Build PWA en cours..." -ForegroundColor Yellow
npm run build:pwa

# Vérifier que la build a réussi
if (-not (Test-Path "dist")) {
    Write-Host "❌ Erreur: La build a échoué" -ForegroundColor Red
    exit 1
}

Write-Host "✅ Build PWA terminée avec succès!" -ForegroundColor Green
Write-Host ""
Write-Host "📁 Fichiers générés dans le répertoire 'dist/':" -ForegroundColor Cyan
Get-ChildItem dist | Format-Table Name, Length, LastWriteTime

Write-Host ""
Write-Host "🌐 Pour tester la PWA localement:" -ForegroundColor Cyan
Write-Host "   npm run preview:pwa" -ForegroundColor White
Write-Host ""
Write-Host "🐳 Pour déployer avec Docker:" -ForegroundColor Cyan
Write-Host "   docker build -f Dockerfile.production -t pont-bascule-pwa ." -ForegroundColor White
Write-Host "   docker run -p 3000:80 pont-bascule-pwa" -ForegroundColor White
Write-Host ""
Write-Host "📱 La PWA sera accessible sur http://localhost:3000" -ForegroundColor Green
