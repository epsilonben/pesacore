# 📱 PWA - Pesacore

## 🎯 Configuration PWA activée !

L'application Pesacore est maintenant configurée comme une **Progressive Web App (PWA)** pour la production.

## ✨ Fonctionnalités PWA

### 🔧 **Installation**
- **Installable** sur mobile et desktop
- **Icônes PWA** personnalisées (192x192 et 512x512)
- **Manifest** configuré avec métadonnées complètes

### 📱 **Expérience mobile**
- **Responsive design** optimisé pour tous les écrans
- **Mode hors ligne** avec cache intelligent
- **Notifications push** (préparé pour l'implémentation)

### ⚡ **Performance**
- **Cache stratégique** avec Workbox
- **Chargement rapide** des ressources
- **Optimisation** des bundles JavaScript

## 🚀 Déploiement

### **1. Build PWA**
```bash
# Build PWA pour production
npm run build:pwa

# Preview PWA localement
npm run preview:pwa
```

### **2. Scripts de déploiement**
```bash
# Linux/Mac
./deploy-pwa.sh

# Windows PowerShell
.\deploy-pwa.ps1
```

### **3. Docker PWA**
```bash
# Build image PWA
docker build -f Dockerfile.production -t pont-bascule-pwa .

# Lancer le conteneur PWA
docker run -p 3000:80 pont-bascule-pwa
```

### **4. Docker Compose PWA**
```bash
# Lancer avec docker-compose PWA
docker-compose -f docker-compose.pwa.yml up
```

## 📁 Structure PWA

```
frontend/
├── public/
│   ├── pwa-192x192.svg      # Icône PWA 192x192
│   ├── pwa-512x512.svg      # Icône PWA 512x512
│   └── manifest.json        # Manifest PWA
├── dist/                    # Build PWA (généré)
│   ├── sw.js               # Service Worker
│   ├── workbox-*.js        # Workbox runtime
│   └── manifest.webmanifest # Manifest généré
├── vite.config.ts          # Configuration Vite + PWA
├── Dockerfile.production   # Docker PWA
├── nginx-pwa.conf         # Configuration Nginx PWA
└── docker-compose.pwa.yml # Docker Compose PWA
```

## ⚙️ Configuration

### **Vite PWA Plugin**
- **Mode**: `generateSW` (Service Worker généré)
- **Cache**: 5 MB maximum par fichier
- **Stratégie**: NetworkFirst pour les API
- **Précache**: 26 entrées (4.18 MB)

### **Workbox Configuration**
```typescript
workbox: {
  globPatterns: ['**/*.{js,css,html,ico,png,svg}'],
  maximumFileSizeToCacheInBytes: 5 * 1024 * 1024, // 5 MB
  runtimeCaching: [
    {
      urlPattern: /^https:\/\/api\.local\.ci\/.*/i,
      handler: 'NetworkFirst',
      options: {
        cacheName: 'api-cache',
        expiration: {
          maxEntries: 100,
          maxAgeSeconds: 60 * 60 * 24 // 24 heures
        }
      }
    }
  ]
}
```

## 🔍 Vérification PWA

### **1. Lighthouse PWA Audit**
1. Ouvrir l'application dans Chrome
2. F12 → Lighthouse
3. Sélectionner "Progressive Web App"
4. Lancer l'audit

### **2. Chrome DevTools**
- **Application** → **Manifest** : Vérifier le manifest
- **Application** → **Service Workers** : Vérifier le SW
- **Application** → **Storage** : Vérifier le cache

### **3. Test d'installation**
- **Chrome** : Icône d'installation dans la barre d'adresse
- **Mobile** : "Ajouter à l'écran d'accueil"
- **Desktop** : Installation via le menu Chrome

## 📊 Métriques PWA

### **Performance**
- **First Contentful Paint**: < 2s
- **Largest Contentful Paint**: < 2.5s
- **Cumulative Layout Shift**: < 0.1
- **Time to Interactive**: < 3s

### **PWA Score**
- **Installable**: ✅
- **PWA Optimized**: ✅
- **Fast and Reliable**: ✅
- **Engaging**: ✅

## 🛠️ Maintenance

### **Mise à jour du cache**
```javascript
// Le Service Worker se met à jour automatiquement
// Les utilisateurs reçoivent la nouvelle version au prochain chargement
```

### **Nettoyage du cache**
```javascript
// Vider le cache manuellement si nécessaire
caches.keys().then(names => {
  names.forEach(name => caches.delete(name));
});
```

## 🐛 Dépannage

### **Problèmes courants**
1. **Service Worker ne se charge pas**
   - Vérifier la console pour les erreurs
   - S'assurer que l'application est servie en HTTPS

2. **Cache ne se met pas à jour**
   - Forcer le rechargement (Ctrl+Shift+R)
   - Vider le cache du navigateur

3. **Installation échoue**
   - Vérifier le manifest.json
   - S'assurer que les icônes sont accessibles

## 📞 Support

Pour toute question sur la configuration PWA :
- Vérifier les logs du Service Worker
- Consulter la documentation Workbox
- Tester avec différents navigateurs

---

**🎉 Votre application Pesacore est maintenant une PWA complète !**
