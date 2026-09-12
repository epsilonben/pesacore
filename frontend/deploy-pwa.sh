#!/bin/bash

# Script de déploiement PWA pour la production
echo "🚀 Déploiement PWA - Pesacore"
echo "======================================"

# Vérifier que nous sommes dans le bon répertoire
if [ ! -f "package.json" ]; then
    echo "❌ Erreur: Ce script doit être exécuté depuis le répertoire frontend"
    exit 1
fi

# Nettoyer les builds précédentes
echo "🧹 Nettoyage des builds précédentes..."
rm -rf dist/
rm -rf node_modules/.vite/

# Installer les dépendances
echo "📦 Installation des dépendances..."
npm ci

# Build PWA
echo "🔨 Build PWA en cours..."
npm run build:pwa

# Vérifier que la build a réussi
if [ ! -d "dist" ]; then
    echo "❌ Erreur: La build a échoué"
    exit 1
fi

echo "✅ Build PWA terminée avec succès!"
echo ""
echo "📁 Fichiers générés dans le répertoire 'dist/':"
ls -la dist/

echo ""
echo "🌐 Pour tester la PWA localement:"
echo "   npm run preview:pwa"
echo ""
echo "🐳 Pour déployer avec Docker:"
echo "   docker build -f Dockerfile.production -t pont-bascule-pwa ."
echo "   docker run -p 3000:80 pont-bascule-pwa"
echo ""
echo "📱 La PWA sera accessible sur http://localhost:3000"
