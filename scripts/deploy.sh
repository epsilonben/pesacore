#!/bin/bash

# Script de déploiement Pont Bascule Frontend
# Usage: ./deploy.sh [staging|production]

set -e

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
ENVIRONMENT=${1:-staging}

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction de logging
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
}

# Vérification des prérequis
check_prerequisites() {
    log "Vérification des prérequis..."
    
    if ! command -v docker &> /dev/null; then
        error "Docker n'est pas installé"
        exit 1
    fi
    
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose n'est pas installé"
        exit 1
    fi
    
    if ! docker info &> /dev/null; then
        error "Docker n'est pas démarré ou vous n'avez pas les permissions"
        exit 1
    fi
    
    log "Prérequis vérifiés ✓"
}

# Vérification de l'environnement
check_environment() {
    log "Vérification de l'environnement: $ENVIRONMENT"
    
    case $ENVIRONMENT in
        staging|production)
            log "Environnement valide: $ENVIRONMENT"
            ;;
        *)
            error "Environnement invalide. Utilisez 'staging' ou 'production'"
            exit 1
            ;;
    esac
}

# Sauvegarde de la version actuelle
backup_current_version() {
    log "Sauvegarde de la version actuelle..."
    
    if docker ps -q -f name=pesacore-frontend | grep -q .; then
        docker tag pesacore-frontend:latest pesacore-frontend:backup-$(date +%Y%m%d-%H%M%S) || true
        log "Version sauvegardée ✓"
    else
        warn "Aucun conteneur frontend en cours d'exécution"
    fi
}

# Construction de l'image
build_image() {
    log "Construction de l'image Docker..."
    
    cd "$PROJECT_DIR/frontend"
    
    # Construction avec cache et optimisations
    docker build \
        --build-arg NODE_ENV=production \
        --cache-from pesacore-frontend:latest \
        --tag pesacore-frontend:latest \
        --tag pesacore-frontend:$ENVIRONMENT-$(date +%Y%m%d-%H%M%S) \
        .
    
    log "Image construite ✓"
}

# Tests de l'image
test_image() {
    log "Tests de l'image..."
    
    # Test de la configuration nginx
    docker run --rm pesacore-frontend:latest nginx -t
    
    # Test du endpoint de santé
    CONTAINER_ID=$(docker run -d -p 3000:3000 pesacore-frontend:latest)
    sleep 10
    
    if curl -f http://localhost:3000/health &> /dev/null; then
        log "Tests de santé réussis ✓"
    else
        error "Tests de santé échoués"
        docker logs $CONTAINER_ID
        docker stop $CONTAINER_ID
        exit 1
    fi
    
    docker stop $CONTAINER_ID
    log "Tests de l'image réussis ✓"
}

# Déploiement
deploy() {
    log "Déploiement en cours..."
    
    cd "$PROJECT_DIR"
    
    # Arrêt du conteneur actuel
    if docker ps -q -f name=pesacore-frontend | grep -q .; then
        log "Arrêt du conteneur actuel..."
        docker-compose stop frontend
    fi
    
    # Démarrage du nouveau conteneur
    log "Démarrage du nouveau conteneur..."
    docker-compose up -d frontend
    
    # Attente du démarrage
    log "Attente du démarrage du conteneur..."
    sleep 15
    
    # Vérification de la santé
    if curl -f http://localhost:3000/health &> /dev/null; then
        log "Déploiement réussi ✓"
    else
        error "Déploiement échoué - le service n'est pas en bonne santé"
        docker-compose logs frontend
        exit 1
    fi
}

# Tests post-déploiement
post_deployment_tests() {
    log "Tests post-déploiement..."
    
    # Test de base
    if curl -f http://localhost:3000/ &> /dev/null; then
        log "Test de base réussi ✓"
    else
        warn "Test de base échoué"
    fi
    
    # Test de l'API proxy
    if curl -f http://localhost:3000/api/ &> /dev/null; then
        log "Test de l'API proxy réussi ✓"
    else
        warn "Test de l'API proxy échoué"
    fi
    
    # Vérification des logs
    log "Vérification des logs..."
    docker-compose logs --tail=20 frontend
}

# Nettoyage
cleanup() {
    log "Nettoyage des anciennes images..."
    
    # Suppression des images de sauvegarde de plus de 7 jours
    docker images pesacore-frontend:backup-* --format "table {{.Repository}}:{{.Tag}}\t{{.CreatedAt}}" | \
    awk '$2 ~ /backup-/ {split($2, a, "-"); if (a[2] < "'$(date -d '7 days ago' +%Y%m%d)'") print $1":"$2}' | \
    xargs -r docker rmi || true
    
    # Nettoyage Docker
    docker system prune -f
    
    log "Nettoyage terminé ✓"
}

# Fonction principale
main() {
    log "=== Déploiement Pont Bascule Frontend ==="
    log "Environnement: $ENVIRONMENT"
    log "Répertoire: $PROJECT_DIR"
    
    check_prerequisites
    check_environment
    backup_current_version
    build_image
    test_image
    deploy
    post_deployment_tests
    cleanup
    
    log "=== Déploiement terminé avec succès ==="
}

# Gestion des erreurs
trap 'error "Erreur lors du déploiement. Vérifiez les logs."; exit 1' ERR

# Exécution du script
main "$@"
