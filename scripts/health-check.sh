#!/bin/bash

# Script de vérification de santé Pont Bascule
# Usage: ./health-check.sh [detailed]

set -e

DETAILED=${1:-false}
HEALTH_STATUS=0

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Fonction de logging
log() {
    echo -e "${GREEN}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

warn() {
    echo -e "${YELLOW}[$(date +'%Y-%m-%d %H:%M:%S')] WARNING:${NC} $1"
}

error() {
    echo -e "${RED}[$(date +'%Y-%m-%d %H:%M:%S')] ERROR:${NC} $1"
    HEALTH_STATUS=1
}

# Vérification des conteneurs Docker
check_docker_containers() {
    log "Vérification des conteneurs Docker..."
    
    # Vérification du statut des conteneurs
    if ! docker-compose ps | grep -q "Up"; then
        error "Aucun conteneur n'est en cours d'exécution"
        return 1
    fi
    
    # Vérification spécifique du frontend
    if docker ps -q -f name=pesacore-frontend -f status=running | grep -q .; then
        log "✓ Conteneur frontend en cours d'exécution"
    else
        error "✗ Conteneur frontend non en cours d'exécution"
    fi
    
    # Vérification du nginx proxy
    if docker ps -q -f name=pont-bascule-nginx-proxy -f status=running | grep -q .; then
        log "✓ Conteneur nginx-proxy en cours d'exécution"
    else
        error "✗ Conteneur nginx-proxy non en cours d'exécution"
    fi
    
    # Vérification de Redis
    if docker ps -q -f name=pont-bascule-redis -f status=running | grep -q .; then
        log "✓ Conteneur Redis en cours d'exécution"
    else
        error "✗ Conteneur Redis non en cours d'exécution"
    fi
}

# Vérification des endpoints de santé
check_health_endpoints() {
    log "Vérification des endpoints de santé..."
    
    # Frontend health check
    if curl -f -s http://localhost:3000/health &> /dev/null; then
        log "✓ Endpoint de santé frontend accessible"
    else
        error "✗ Endpoint de santé frontend inaccessible"
    fi
    
    # Nginx proxy health check
    if curl -f -s http://localhost/health &> /dev/null; then
        log "✓ Endpoint de santé nginx accessible"
    else
        error "✗ Endpoint de santé nginx inaccessible"
    fi
    
    # API proxy check
    if curl -f -s http://localhost/api/ &> /dev/null; then
        log "✓ Proxy API accessible"
    else
        error "✗ Proxy API inaccessible"
    fi
}

# Vérification des ressources système
check_system_resources() {
    log "Vérification des ressources système..."
    
    # Utilisation de la mémoire
    MEMORY_USAGE=$(free | grep Mem | awk '{printf "%.1f", $3/$2 * 100.0}')
    if (( $(echo "$MEMORY_USAGE < 80" | bc -l) )); then
        log "✓ Utilisation mémoire: ${MEMORY_USAGE}%"
    else
        warn "⚠ Utilisation mémoire élevée: ${MEMORY_USAGE}%"
    fi
    
    # Utilisation du disque
    DISK_USAGE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
    if [ "$DISK_USAGE" -lt 80 ]; then
        log "✓ Utilisation disque: ${DISK_USAGE}%"
    else
        warn "⚠ Utilisation disque élevée: ${DISK_USAGE}%"
    fi
    
    # Charge système
    LOAD_AVERAGE=$(uptime | awk -F'load average:' '{print $2}' | awk '{print $1}' | sed 's/,//')
    if (( $(echo "$LOAD_AVERAGE < 2.0" | bc -l) )); then
        log "✓ Charge système: $LOAD_AVERAGE"
    else
        warn "⚠ Charge système élevée: $LOAD_AVERAGE"
    fi
}

# Vérification des logs
check_logs() {
    log "Vérification des logs..."
    
    # Vérification des erreurs récentes
    ERROR_COUNT=$(docker-compose logs --tail=100 frontend 2>/dev/null | grep -i error | wc -l)
    if [ "$ERROR_COUNT" -eq 0 ]; then
        log "✓ Aucune erreur récente dans les logs frontend"
    else
        warn "⚠ $ERROR_COUNT erreur(s) récente(s) dans les logs frontend"
    fi
    
    # Vérification des logs nginx
    NGINX_ERROR_COUNT=$(docker-compose logs --tail=100 nginx-proxy 2>/dev/null | grep -i error | wc -l)
    if [ "$NGINX_ERROR_COUNT" -eq 0 ]; then
        log "✓ Aucune erreur récente dans les logs nginx"
    else
        warn "⚠ $NGINX_ERROR_COUNT erreur(s) récente(s) dans les logs nginx"
    fi
}

# Vérification des métriques
check_metrics() {
    log "Vérification des métriques..."
    
    # Vérification de Prometheus
    if curl -f -s http://localhost:9090/-/healthy &> /dev/null; then
        log "✓ Prometheus accessible"
    else
        warn "⚠ Prometheus inaccessible"
    fi
    
    # Vérification de Grafana
    if curl -f -s http://localhost:3001/api/health &> /dev/null; then
        log "✓ Grafana accessible"
    else
        warn "⚠ Grafana inaccessible"
    fi
    
    # Vérification d'Elasticsearch
    if curl -f -s http://localhost:9200/_cluster/health &> /dev/null; then
        log "✓ Elasticsearch accessible"
    else
        warn "⚠ Elasticsearch inaccessible"
    fi
}

# Vérification de la connectivité réseau
check_network_connectivity() {
    log "Vérification de la connectivité réseau..."
    
    # Vérification de la connectivité à l'API externe
    if curl -f -s --connect-timeout 10 https://api.local.ci/api/v1/ &> /dev/null; then
        log "✓ Connectivité à l'API externe OK"
    else
        warn "⚠ Connectivité à l'API externe défaillante"
    fi
    
    # Vérification des ports ouverts
    PORTS=(80 443 3000 3001 5432 6379 9090 9200 5601)
    for port in "${PORTS[@]}"; do
        if netstat -tuln 2>/dev/null | grep -q ":$port "; then
            log "✓ Port $port ouvert"
        else
            warn "⚠ Port $port fermé"
        fi
    done
}

# Vérification détaillée
check_detailed() {
    if [ "$DETAILED" = "detailed" ]; then
        log "=== Vérification détaillée ==="
        
        # Informations sur les conteneurs
        log "Statut détaillé des conteneurs:"
        docker-compose ps
        
        # Utilisation des ressources par conteneur
        log "Utilisation des ressources par conteneur:"
        docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.NetIO}}\t{{.BlockIO}}"
        
        # Logs récents
        log "Logs récents du frontend:"
        docker-compose logs --tail=20 frontend
        
        # Logs récents de nginx
        log "Logs récents de nginx:"
        docker-compose logs --tail=20 nginx-proxy
    fi
}

# Fonction principale
main() {
    log "=== Vérification de santé Pont Bascule ==="
    
    check_docker_containers
    check_health_endpoints
    check_system_resources
    check_logs
    check_metrics
    check_network_connectivity
    check_detailed
    
    if [ $HEALTH_STATUS -eq 0 ]; then
        log "=== Système en bonne santé ✓ ==="
        exit 0
    else
        error "=== Problèmes détectés ✗ ==="
        exit 1
    fi
}

# Exécution du script
main "$@"
