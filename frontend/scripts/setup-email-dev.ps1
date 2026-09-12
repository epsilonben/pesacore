# Script de configuration de l'environnement email pour le développement
# Pesacore - Frontend (Windows PowerShell)

Write-Host "🚀 Configuration de l'environnement email pour le développement..." -ForegroundColor Green
Write-Host ""

# Vérifier si Docker est installé
try {
    $dockerVersion = docker --version 2>$null
    if ($dockerVersion) {
        Write-Host "✅ Docker détecté: $dockerVersion" -ForegroundColor Green
        
        # Vérifier si Mailhog est déjà en cours d'exécution
        $mailhogRunning = docker ps 2>$null | Select-String "mailhog"
        if ($mailhogRunning) {
            Write-Host "ℹ️  Mailhog est déjà en cours d'exécution" -ForegroundColor Yellow
        } else {
            Write-Host "📧 Démarrage de Mailhog..." -ForegroundColor Blue
            docker run -d --name mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog
            Write-Host "✅ Mailhog démarré sur le port 1025 (SMTP) et 8025 (Web)" -ForegroundColor Green
        }
        
        Write-Host ""
        Write-Host "🌐 Interface web Mailhog: http://localhost:8025" -ForegroundColor Cyan
        Write-Host "📧 Port SMTP: localhost:1025" -ForegroundColor Cyan
        
    } else {
        throw "Docker non trouvé"
    }
} catch {
    Write-Host "❌ Docker n'est pas installé ou accessible" -ForegroundColor Red
    Write-Host "📋 Alternatives:" -ForegroundColor Yellow
    Write-Host "   - Installer Docker Desktop: https://docs.docker.com/desktop/install/windows/" -ForegroundColor White
    Write-Host "   - Utiliser un autre serveur SMTP local" -ForegroundColor White
}

Write-Host ""
Write-Host "📝 Configuration des variables d'environnement:" -ForegroundColor Blue
Write-Host ""

# Créer le fichier .env.local s'il n'existe pas
if (-not (Test-Path ".env.local")) {
    Write-Host "📄 Création du fichier .env.local..." -ForegroundColor Blue
    
    $envContent = @"
# Configuration Email pour le Développement
VITE_EMAIL_HOST=localhost
VITE_EMAIL_PORT=1025
VITE_EMAIL_USER=
VITE_EMAIL_PASS=
VITE_EMAIL_FROM=noreply@pontbascule.com

# URL de l'application pour les liens d'activation
VITE_APP_URL=http://localhost:3000
"@
    
    $envContent | Out-File -FilePath ".env.local" -Encoding UTF8
    Write-Host "✅ Fichier .env.local créé" -ForegroundColor Green
} else {
    Write-Host "ℹ️  Le fichier .env.local existe déjà" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "🔧 Vérification de la configuration..." -ForegroundColor Blue

# Vérifier si les packages email sont installés
try {
    $nodemailerInstalled = npm list nodemailer 2>$null
    if ($nodemailerInstalled) {
        Write-Host "✅ Nodemailer installé" -ForegroundColor Green
    } else {
        throw "Nodemailer non installé"
    }
} catch {
    Write-Host "❌ Nodemailer non installé" -ForegroundColor Red
    Write-Host "📦 Installation des packages email..." -ForegroundColor Blue
    npm install nodemailer @types/nodemailer email-templates
}

Write-Host ""
Write-Host "🎯 Prochaines étapes:" -ForegroundColor Cyan
Write-Host "1. Démarrer l'application: npm run dev" -ForegroundColor White
Write-Host "2. Accéder à /administration/email-test pour tester le service" -ForegroundColor White
Write-Host "3. Vérifier les emails dans Mailhog: http://localhost:8025" -ForegroundColor White
Write-Host ""
Write-Host "✅ Configuration terminée !" -ForegroundColor Green

# Pause pour permettre à l'utilisateur de lire les informations
Write-Host ""
Write-Host "Appuyez sur une touche pour continuer..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
