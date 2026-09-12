#!/bin/bash

# Script pour exécuter les migrations avec Docker
echo "🔄 Exécution des migrations pour l'app settings..."

# Exécuter les migrations
docker-compose exec web python manage.py makemigrations settings
docker-compose exec web python manage.py migrate

echo "✅ Migrations terminées !"
