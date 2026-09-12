#!/bin/bash

# Script de sauvegarde automatique de la base de données Pont Bascule
echo "💾 Sauvegarde de la base de données Pont Bascule"
echo "================================================"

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

# Créer le répertoire de sauvegarde s'il n'existe pas
mkdir -p backups

# Nom du fichier de sauvegarde avec timestamp
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="backups/pont_bascule_backup_${TIMESTAMP}.sql"

echo "📅 Date de sauvegarde: $(date)"
echo "📁 Fichier de sauvegarde: $BACKUP_FILE"

# Créer la sauvegarde
echo "🔄 Création de la sauvegarde..."
docker exec backend-db-1 pg_dump -U pont_bascule -d pont_bascule --verbose --clean --no-owner --no-privileges > "$BACKUP_FILE"

if [ $? -eq 0 ]; then
    # Compresser la sauvegarde
    echo "🗜️  Compression de la sauvegarde..."
    gzip "$BACKUP_FILE"
    BACKUP_FILE="${BACKUP_FILE}.gz"
    
    # Obtenir la taille du fichier
    FILE_SIZE=$(du -h "$BACKUP_FILE" | cut -f1)
    
    echo "✅ Sauvegarde créée avec succès!"
    echo "📊 Taille du fichier: $FILE_SIZE"
    echo "📁 Emplacement: $BACKUP_FILE"
    
    # Garder seulement les 10 dernières sauvegardes
    echo "🧹 Nettoyage des anciennes sauvegardes..."
    cd backups
    ls -t pont_bascule_backup_*.sql.gz | tail -n +11 | xargs -r rm
    cd ..
    
    echo ""
    echo "📋 Sauvegardes disponibles:"
    ls -lah backups/pont_bascule_backup_*.sql.gz 2>/dev/null || echo "Aucune sauvegarde trouvée"
    
else
    echo "❌ Erreur lors de la création de la sauvegarde"
    exit 1
fi

echo ""
echo "🎉 Sauvegarde terminée avec succès!"
echo "💡 Pour restaurer: ./restore_database.sh $BACKUP_FILE"
