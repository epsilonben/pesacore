# Script de démarrage rapide pour Pont Bascule (PowerShell)
# Usage: .\quick_start.ps1 [test|production]

param(
    [Parameter(Position=0)]
    [ValidateSet("test", "production", "stop", "logs", "status", "help")]
    [string]$Command = "help"
)

# Fonction pour afficher les messages
function Write-Info {
    param([string]$Message)
    Write-Host "[INFO] $Message" -ForegroundColor Blue
}

function Write-Success {
    param([string]$Message)
    Write-Host "[SUCCESS] $Message" -ForegroundColor Green
}

function Write-Warning {
    param([string]$Message)
    Write-Host "[WARNING] $Message" -ForegroundColor Yellow
}

function Write-Error {
    param([string]$Message)
    Write-Host "[ERROR] $Message" -ForegroundColor Red
}

# Fonction pour vérifier les prérequis
function Test-Prerequisites {
    Write-Info "Vérification des prérequis..."
    
    # Vérifier Docker
    if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
        Write-Error "Docker n'est pas installé"
        exit 1
    }
    
    # Vérifier Docker Compose
    if (-not (Get-Command docker-compose -ErrorAction SilentlyContinue)) {
        Write-Error "Docker Compose n'est pas installé"
        exit 1
    }
    
    Write-Success "Prérequis vérifiés"
}

# Fonction pour démarrer l'environnement de test
function Start-TestEnvironment {
    Write-Info "Démarrage de l'environnement de test..."
    
    # Démarrer les services
    docker-compose up -d db
    Write-Info "Attente de la base de données..."
    Start-Sleep -Seconds 10
    
    docker-compose up -d web
    Write-Info "Attente de l'application..."
    Start-Sleep -Seconds 5
    
    # Exécuter le script de déploiement test
    Write-Info "Exécution du script de déploiement test..."
    docker-compose exec web python /app/deploy_test.py
    
    Write-Success "Environnement de test démarré!"
    Write-Info "URL: http://localhost:8000"
    Write-Info "Utilisateur: admin"
    Write-Info "Mot de passe: admin123"
}

# Fonction pour démarrer l'environnement de production
function Start-ProductionEnvironment {
    Write-Info "Démarrage de l'environnement de production..."
    
    # Vérifier le fichier .env
    if (-not (Test-Path .env)) {
        Write-Warning "Fichier .env non trouvé, copie de .env.example..."
        Copy-Item .env.example .env
        Write-Warning "Veuillez configurer le fichier .env avant de continuer"
        exit 1
    }
    
    # Démarrer tous les services
    docker-compose up -d
    
    Write-Info "Attente des services..."
    Start-Sleep -Seconds 15
    
    # Exécuter le script de déploiement production
    Write-Info "Exécution du script de déploiement production..."
    docker-compose exec web python /app/deploy_production.py
    
    Write-Success "Environnement de production démarré!"
}

# Fonction pour arrêter l'environnement
function Stop-Environment {
    Write-Info "Arrêt de l'environnement..."
    docker-compose down
    Write-Success "Environnement arrêté"
}

# Fonction pour afficher l'aide
function Show-Help {
    Write-Host "Script de démarrage rapide pour Pont Bascule" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Usage: .\quick_start.ps1 [COMMAND]" -ForegroundColor White
    Write-Host ""
    Write-Host "Commands:" -ForegroundColor Yellow
    Write-Host "  test        Démarrer l'environnement de test"
    Write-Host "  production  Démarrer l'environnement de production"
    Write-Host "  stop        Arrêter l'environnement"
    Write-Host "  logs        Afficher les logs"
    Write-Host "  status      Afficher le statut des services"
    Write-Host "  help        Afficher cette aide"
    Write-Host ""
    Write-Host "Exemples:" -ForegroundColor Green
    Write-Host "  .\quick_start.ps1 test        # Démarrer en mode test"
    Write-Host "  .\quick_start.ps1 production  # Démarrer en mode production"
    Write-Host "  .\quick_start.ps1 stop        # Arrêter tous les services"
    Write-Host "  .\quick_start.ps1 logs        # Voir les logs"
}

# Fonction pour afficher les logs
function Show-Logs {
    Write-Info "Affichage des logs..."
    docker-compose logs -f
}

# Fonction pour afficher le statut
function Show-Status {
    Write-Info "Statut des services:"
    docker-compose ps
}

# Fonction principale
function Main {
    switch ($Command) {
        "test" {
            Test-Prerequisites
            Start-TestEnvironment
        }
        "production" {
            Test-Prerequisites
            Start-ProductionEnvironment
        }
        "stop" {
            Stop-Environment
        }
        "logs" {
            Show-Logs
        }
        "status" {
            Show-Status
        }
        "help" {
            Show-Help
        }
        default {
            Write-Error "Commande inconnue: $Command"
            Show-Help
            exit 1
        }
    }
}

# Exécuter la fonction principale
Main
