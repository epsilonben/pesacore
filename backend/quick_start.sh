#!/bin/bash

# Script de démarrage rapide pour Pont Bascule
# Usage: ./quick_start.sh [test|production]

set -e

# Couleurs pour les messages
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Fonction pour afficher les messages
print_message() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Fonction pour vérifier les prérequis
check_prerequisites() {
    print_message "Vérification des prérequis..."
    
    # Vérifier Docker
    if ! command -v docker &> /dev/null; then
        print_error "Docker n'est pas installé"
        exit 1
    fi
    
    # Vérifier Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        print_error "Docker Compose n'est pas installé"
        exit 1
    fi
    
    print_success "Prérequis vérifiés"
}

# Fonction pour démarrer l'environnement de test
start_test_environment() {
    print_message "Démarrage de l'environnement de test..."
    
    # Démarrer les services
    docker-compose up -d db
    print_message "Attente de la base de données..."
    sleep 10
    
    docker-compose up -d web
    print_message "Attente de l'application..."
    sleep 5
    
    # Exécuter le script de déploiement test
    print_message "Exécution du script de déploiement test..."
    docker-compose exec web python /app/deploy_test.py
    
    print_success "Environnement de test démarré!"
    print_message "URL: http://localhost:8000"
    print_message "Utilisateur: admin"
    print_message "Mot de passe: admin123"
}

# Fonction pour démarrer l'environnement de production
start_production_environment() {
    print_message "Démarrage de l'environnement de production..."
    
    # Vérifier le fichier .env
    if [ ! -f .env ]; then
        print_warning "Fichier .env non trouvé, copie de .env.example..."
        cp .env.example .env
        print_warning "Veuillez configurer le fichier .env avant de continuer"
        exit 1
    fi
    
    # Démarrer tous les services
    docker-compose up -d
    
    print_message "Attente des services..."
    sleep 15
    
    # Exécuter le script de déploiement production
    print_message "Exécution du script de déploiement production..."
    docker-compose exec web python /app/deploy_production.py
    
    print_success "Environnement de production démarré!"
}

# Fonction pour arrêter l'environnement
stop_environment() {
    print_message "Arrêt de l'environnement..."
    docker-compose down
    print_success "Environnement arrêté"
}

# Fonction pour afficher l'aide
show_help() {
    echo "Script de démarrage rapide pour Pont Bascule"
    echo ""
    echo "Usage: $0 [COMMAND]"
    echo ""
    echo "Commands:"
    echo "  test        Démarrer l'environnement de test"
    echo "  production  Démarrer l'environnement de production"
    echo "  stop        Arrêter l'environnement"
    echo "  logs        Afficher les logs"
    echo "  status      Afficher le statut des services"
    echo "  help        Afficher cette aide"
    echo ""
    echo "Exemples:"
    echo "  $0 test        # Démarrer en mode test"
    echo "  $0 production  # Démarrer en mode production"
    echo "  $0 stop        # Arrêter tous les services"
    echo "  $0 logs        # Voir les logs"
}

# Fonction pour afficher les logs
show_logs() {
    print_message "Affichage des logs..."
    docker-compose logs -f
}

# Fonction pour afficher le statut
show_status() {
    print_message "Statut des services:"
    docker-compose ps
}

# Fonction principale
main() {
    case "${1:-help}" in
        test)
            check_prerequisites
            start_test_environment
            ;;
        production)
            check_prerequisites
            start_production_environment
            ;;
        stop)
            stop_environment
            ;;
        logs)
            show_logs
            ;;
        status)
            show_status
            ;;
        help|--help|-h)
            show_help
            ;;
        *)
            print_error "Commande inconnue: $1"
            show_help
            exit 1
            ;;
    esac
}

# Exécuter la fonction principale
main "$@"
