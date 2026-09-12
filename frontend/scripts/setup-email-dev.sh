#!/bin/bash

# Script de configuration de l'environnement email pour le développement
# Pesacore - Frontend

echo "🚀 Configuration de l'environnement email pour le développement..."
echo ""

# Vérifier si Docker est installé
if command -v docker &> /dev/null; then
    echo "✅ Docker détecté"
    
    # Vérifier si Mailhog est déjà en cours d'exécution
    if docker ps | grep -q mailhog; then
        echo "ℹ️  Mailhog est déjà en cours d'exécution"
    else
        echo "📧 Démarrage de Mailhog..."
        docker run -d --name mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog
        echo "✅ Mailhog démarré sur le port 1025 (SMTP) et 8025 (Web)"
    fi
    
    echo ""
    echo "🌐 Interface web Mailhog: http://localhost:8025"
    echo "📧 Port SMTP: localhost:1025"
    
else
    echo "❌ Docker n'est pas installé"
    echo "📋 Alternatives:"
    echo "   - Installer Docker: https://docs.docker.com/get-docker/"
    echo "   - Utiliser Mailhog directement: go install github.com/mailhog/MailHog@latest"
    echo "   - Utiliser un autre serveur SMTP local"
fi

echo ""
echo "📝 Configuration des variables d'environnement:"
echo ""

# Créer le fichier .env.local s'il n'existe pas
if [ ! -f .env.local ]; then
    echo "📄 Création du fichier .env.local..."
    cat > .env.local << EOF
# Configuration Email pour le Développement
VITE_EMAIL_HOST=localhost
VITE_EMAIL_PORT=1025
VITE_EMAIL_USER=
VITE_EMAIL_PASS=
VITE_EMAIL_FROM=noreply@pontbascule.com

# URL de l'application pour les liens d'activation
VITE_APP_URL=http://localhost:3000
EOF
    echo "✅ Fichier .env.local créé"
else
    echo "ℹ️  Le fichier .env.local existe déjà"
fi

echo ""
echo "🔧 Vérification de la configuration..."

# Vérifier si les packages email sont installés
if npm list nodemailer &> /dev/null; then
    echo "✅ Nodemailer installé"
else
    echo "❌ Nodemailer non installé"
    echo "📦 Installation des packages email..."
    npm install nodemailer @types/nodemailer email-templates
fi

echo ""
echo "🎯 Prochaines étapes:"
echo "1. Démarrer l'application: npm run dev"
echo "2. Accéder à /administration/email-test pour tester le service"
echo "3. Vérifier les emails dans Mailhog: http://localhost:8025"
echo ""
echo "✅ Configuration terminée !"
