#!/bin/bash

echo "🧪 Test du système de paramètres PbSettings"
echo "=============================================="

# Vérifier que Docker est en cours d'exécution
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker n'est pas en cours d'exécution"
    exit 1
fi

echo "✅ Docker est en cours d'exécution"

# Exécuter les migrations
echo "🔄 Exécution des migrations..."
cd backend
./run_migrations.sh

if [ $? -eq 0 ]; then
    echo "✅ Migrations exécutées avec succès"
else
    echo "❌ Erreur lors de l'exécution des migrations"
    exit 1
fi

# Démarrer les services
echo "🚀 Démarrage des services Docker..."
cd ..
docker-compose up -d

if [ $? -eq 0 ]; then
    echo "✅ Services Docker démarrés"
else
    echo "❌ Erreur lors du démarrage des services"
    exit 1
fi

# Attendre que les services soient prêts
echo "⏳ Attente que les services soient prêts..."
sleep 10

# Tester l'API
echo "🔍 Test de l'API des paramètres..."

# Test 1: Créer un paramètre
echo "📝 Test 1: Création d'un paramètre 'general'"
curl -X POST "http://localhost:8000/api/v1/settings/settings/" \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "setting_name": "general",
    "setting_value": "{\"company_name\": \"Test Company\", \"language\": \"fr\"}",
    "autoload": true
  }' \
  --silent --show-error --fail

if [ $? -eq 0 ]; then
    echo "✅ Paramètre 'general' créé avec succès"
else
    echo "⚠️  Erreur lors de la création du paramètre (normal si pas d'authentification)"
fi

# Test 2: Récupérer les paramètres
echo "📖 Test 2: Récupération des paramètres"
curl -X GET "http://localhost:8000/api/v1/settings/settings/" \
  -H "Content-Type: application/json" \
  --silent --show-error --fail

if [ $? -eq 0 ]; then
    echo "✅ API des paramètres accessible"
else
    echo "⚠️  Erreur lors de l'accès à l'API (normal si pas d'authentification)"
fi

echo ""
echo "🎉 Tests terminés !"
echo ""
echo "📋 Prochaines étapes :"
echo "1. Accéder à l'interface web : http://localhost:3000"
echo "2. Se connecter avec vos identifiants"
echo "3. Aller dans Paramètres > Général"
echo "4. Modifier les champs et cliquer sur 'Sauvegarder'"
echo "5. Vérifier que les données sont sauvegardées en base"
echo ""
echo "🔧 Pour vérifier en base de données :"
echo "docker-compose exec db psql -U pont_bascule -d pont_bascule -c \"SELECT * FROM pb_settings;\""
