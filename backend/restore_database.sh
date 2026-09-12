#!/bin/bash

# Script de restauration de la base de données Pont Bascule
echo "🔄 Restauration de la base de données Pont Bascule"
echo "=================================================="

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "docker-compose.yml" ]; then
    echo "❌ Erreur: Ce script doit être exécuté depuis le répertoire backend"
    exit 1
fi

# Vérifier que le conteneur de base de données est en cours d'exécution
if ! docker ps | grep -q "backend-db-1"; then
    echo "❌ Erreur: Le conteneur de base de données n'est pas en cours d'exécution"
    echo "Lancez d'abord: docker-compose up -d db"
    exit 1
fi

# Demander le fichier de dump à restaurer
if [ -z "$1" ]; then
    echo "📁 Fichiers de dump disponibles:"
    ls -la pont_bascule_dump_*.sql 2>/dev/null || echo "Aucun fichier de dump trouvé"
    echo ""
    read -p "Entrez le nom du fichier de dump à restaurer: " DUMP_FILE
else
    DUMP_FILE="$1"
fi

# Vérifier que le fichier existe
if [ ! -f "$DUMP_FILE" ]; then
    echo "❌ Erreur: Le fichier $DUMP_FILE n'existe pas"
    exit 1
fi

echo "📋 Fichier de dump sélectionné: $DUMP_FILE"
echo "📊 Taille du fichier: $(du -h "$DUMP_FILE" | cut -f1)"

# Confirmation
read -p "⚠️  Cette opération va écraser la base de données actuelle. Continuer ? (y/N): " CONFIRM
if [[ ! $CONFIRM =~ ^[Yy]$ ]]; then
    echo "❌ Opération annulée"
    exit 0
fi

echo "🔄 Restauration en cours..."

# Restaurer la base de données
docker exec -i backend-db-1 psql -U pont_bascule -d pont_bascule < "$DUMP_FILE"

if [ $? -eq 0 ]; then
    echo "✅ Restauration terminée avec succès!"
    echo ""
    echo "🔍 Vérification de la restauration:"
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_tables FROM information_schema.tables WHERE table_schema = 'public';"
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_users FROM accounts_user;"
    docker exec backend-db-1 psql -U pont_bascule -d pont_bascule -c "SELECT COUNT(*) as total_pesees FROM weighing_pesée;"
else
    echo "❌ Erreur lors de la restauration"
    exit 1
fi

echo ""
echo "🎉 Base de données restaurée avec succès!"
echo "💡 Redémarrez l'application avec: docker-compose restart web"
