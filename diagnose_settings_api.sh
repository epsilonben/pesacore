#!/bin/bash

echo "🔍 Diagnostic du système PbSettings"
echo "===================================="

# Vérifier Docker
echo "1. Vérification de Docker..."
if docker info > /dev/null 2>&1; then
    echo "   ✅ Docker est en cours d'exécution"
else
    echo "   ❌ Docker n'est pas en cours d'exécution"
    exit 1
fi

# Vérifier les conteneurs
echo "2. Vérification des conteneurs..."
docker-compose ps

# Vérifier si le serveur web répond
echo "3. Test de connectivité du serveur..."
if curl -s http://localhost:8000/health/ > /dev/null; then
    echo "   ✅ Serveur web accessible sur le port 8000"
else
    echo "   ❌ Serveur web non accessible sur le port 8000"
    echo "   💡 Essayez: docker-compose up -d"
fi

# Vérifier les migrations
echo "4. Vérification des migrations..."
if docker-compose exec web python manage.py showmigrations settings 2>/dev/null | grep -q "\[X\]"; then
    echo "   ✅ Migrations settings appliquées"
else
    echo "   ❌ Migrations settings non appliquées"
    echo "   💡 Exécutez: ./backend/run_migrations.sh"
fi

# Tester l'API directement
echo "5. Test de l'API PbSettings..."
echo "   Test GET /api/v1/settings/settings/"
curl -s -o /dev/null -w "   Status: %{http_code}\n" http://localhost:8000/api/v1/settings/settings/

echo "   Test POST /api/v1/settings/settings/bulk-save/"
curl -s -o /dev/null -w "   Status: %{http_code}\n" -X POST http://localhost:8000/api/v1/settings/settings/bulk-save/ \
  -H "Content-Type: application/json" \
  -d '{"settings": {"test": "value"}}'

# Vérifier les URLs Django
echo "6. Vérification des URLs Django..."
echo "   URLs disponibles pour settings:"
docker-compose exec web python manage.py show_urls 2>/dev/null | grep settings || echo "   ❌ Aucune URL settings trouvée"

echo ""
echo "🎯 Solutions possibles:"
echo "1. Démarrer les services: docker-compose up -d"
echo "2. Appliquer les migrations: ./backend/run_migrations.sh"
echo "3. Redémarrer le serveur: docker-compose restart web"
echo "4. Vérifier les logs: docker-compose logs web"
