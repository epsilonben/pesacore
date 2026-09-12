# 🐛 Résolution de Problèmes

## Vue d'ensemble

Ce guide vous aide à diagnostiquer et résoudre les problèmes courants rencontrés avec l'application Pont Bascule CCA.

## 🔌 Problèmes de Connexion

### Application ne se charge pas

#### Symptômes
- Page blanche ou erreur de chargement
- Message "Impossible de charger l'application"
- Timeout de connexion

#### Solutions
1. **Vérifier la connexion internet**
   ```bash
   # Tester la connectivité
   ping google.com
   ```

2. **Actualiser la page**
   - Appuyer sur `F5` ou `Ctrl+F5` (hard refresh)
   - Vider le cache du navigateur

3. **Vérifier l'URL**
   - S'assurer que l'URL est correcte
   - Vérifier que le serveur backend est démarré

4. **Vérifier les logs du navigateur**
   - Ouvrir les DevTools (`F12`)
   - Onglet Console pour voir les erreurs
   - Onglet Network pour vérifier les requêtes

#### Codes d'erreur courants
- **ERR_NETWORK_CHANGED** : Problème de réseau
- **ERR_CONNECTION_REFUSED** : Serveur inaccessible
- **ERR_TIMED_OUT** : Timeout de connexion
- **ERR_NAME_NOT_RESOLVED** : Problème DNS

### Erreurs de synchronisation

#### Symptômes
- Indicateur de synchronisation qui reste orange
- Message "Erreur de synchronisation"
- Données non synchronisées

#### Solutions
1. **Vérifier la connexion réseau**
   ```typescript
   // Test de connectivité dans la console
   fetch('/weighing/api/pesees/')
     .then(response => console.log('API accessible:', response.ok))
     .catch(error => console.error('API inaccessible:', error));
   ```

2. **Forcer la synchronisation**
   - Cliquer sur l'indicateur de synchronisation
   - Sélectionner "Synchroniser maintenant"
   - Attendre la confirmation

3. **Vérifier l'espace de stockage**
   ```typescript
   // Vérifier l'espace IndexedDB
   navigator.storage.estimate()
     .then(estimate => console.log('Espace disponible:', estimate.quota));
   ```

4. **Redémarrer l'application**
   - Fermer tous les onglets
   - Redémarrer le navigateur
   - Rouvrir l'application

### Problèmes de détection de connexion

#### Symptômes
- Application reste en mode offline malgré la connexion
- Indicateur de connexion incorrect
- Synchronisation ne se déclenche pas

#### Solutions
1. **Forcer la vérification de connexion**
   ```typescript
   // Dans la console du navigateur
   window.dispatchEvent(new CustomEvent('force-connection-check'));
   ```

2. **Vérifier les paramètres de cache**
   - Désactiver le cache dans les DevTools
   - Utiliser le mode incognito
   - Vider le cache du navigateur

3. **Vérifier les paramètres réseau**
   - Proxy ou VPN qui bloque les requêtes
   - Firewall qui bloque les connexions
   - DNS qui ne résout pas les domaines

## ⚖️ Problèmes de Pesée

### Pont bascule non détecté

#### Symptômes
- Message "Pont bascule non connecté"
- Poids non capturé automatiquement
- Erreur de communication série/USB

#### Solutions
1. **Vérifier les connexions physiques**
   - Câble USB/série bien connecté
   - Ports non endommagés
   - Alimentation du pont bascule

2. **Vérifier les pilotes**
   ```bash
   # Windows - Gestionnaire de périphériques
   # Chercher "Pont bascule" ou "Scale"
   ```

3. **Tester la communication**
   ```typescript
   // Test de communication dans la console
   navigator.serial.requestPort()
     .then(port => console.log('Port série détecté:', port))
     .catch(error => console.error('Erreur port série:', error));
   ```

4. **Redémarrer le pont bascule**
   - Éteindre et rallumer
   - Attendre la stabilisation
   - Retester la connexion

### Poids incorrect ou instable

#### Symptômes
- Valeurs de poids qui fluctuent
- Poids manifestement incorrect
- Erreur de calibration

#### Solutions
1. **Vérifier la stabilité**
   - Surface de pesée propre
   - Pas de vibrations
   - Véhicule bien positionné

2. **Recalibrer le pont**
   - Suivre la procédure de calibration
   - Utiliser des poids étalons
   - Vérifier la précision

3. **Vérifier les paramètres**
   - Unité de mesure (kg/lbs)
   - Précision configurée
   - Tolérance d'erreur

### Erreurs de validation des données

#### Symptômes
- Message "Données invalides"
- Formulaire qui ne se soumet pas
- Erreurs de validation

#### Solutions
1. **Vérifier les champs obligatoires**
   - Tous les champs marqués * sont requis
   - Formats de données corrects
   - Valeurs dans les limites

2. **Vérifier les formats**
   ```typescript
   // Exemples de formats valides
   const formats = {
     plaque: /^[A-Z]{2}-[0-9]{3}-[A-Z]{2}$/, // AB-123-CD
     poids: /^[0-9]+(\.[0-9]+)?$/,           // 1000.5
     date: /^[0-9]{4}-[0-9]{2}-[0-9]{2}$/    // 2025-01-21
   };
   ```

3. **Vérifier les limites**
   - Poids minimum/maximum
   - Longueur des textes
   - Valeurs numériques

## 📱 Problèmes PWA

### Installation échoue

#### Symptômes
- Bouton d'installation ne fonctionne pas
- Message "Installation impossible"
- Application ne s'installe pas

#### Solutions
1. **Vérifier les prérequis**
   - Navigateur compatible (Chrome, Firefox, Safari)
   - Connexion HTTPS
   - Manifest valide

2. **Vérifier le manifest**
   ```json
   {
     "name": "Pont Bascule CCA",
     "short_name": "PontBascule",
     "start_url": "/",
     "display": "standalone",
     "background_color": "#ffffff",
     "theme_color": "#3B82F6",
     "icons": [
       {
         "src": "/pwa-192x192.png",
         "sizes": "192x192",
         "type": "image/png"
       }
     ]
   }
   ```

3. **Forcer l'installation**
   - Menu du navigateur → "Installer l'application"
   - Ou glisser-déposer l'icône sur le bureau

### Mise à jour ne fonctionne pas

#### Symptômes
- Application ne se met pas à jour
- Ancienne version toujours utilisée
- Message "Mise à jour disponible" persistant

#### Solutions
1. **Forcer la mise à jour**
   ```typescript
   // Dans la console
   if ('serviceWorker' in navigator) {
     navigator.serviceWorker.getRegistrations()
       .then(registrations => {
         registrations.forEach(registration => {
           registration.update();
         });
       });
   }
   ```

2. **Vider le cache**
   - DevTools → Application → Storage → Clear storage
   - Ou Ctrl+Shift+Delete → Effacer les données

3. **Réinstaller l'application**
   - Désinstaller l'application PWA
   - Redémarrer le navigateur
   - Réinstaller depuis le site web

## 🔐 Problèmes d'Authentification

### Connexion échoue

#### Symptômes
- Message "Identifiants incorrects"
- Boucle de connexion
- Redirection vers login

#### Solutions
1. **Vérifier les identifiants**
   - Nom d'utilisateur correct
   - Mot de passe correct
   - Majuscules/minuscules

2. **Vérifier le compte**
   - Compte actif
   - Pas de blocage
   - Permissions correctes

3. **Réinitialiser le mot de passe**
   - Utiliser "Mot de passe oublié"
   - Vérifier l'email
   - Suivre les instructions

### Session expirée

#### Symptômes
- Redirection automatique vers login
- Message "Session expirée"
- Perte des données non sauvegardées

#### Solutions
1. **Se reconnecter**
   - Saisir à nouveau les identifiants
   - Compléter l'authentification 2FA

2. **Éviter l'expiration**
   - Rester actif sur l'application
   - Éviter les longues périodes d'inactivité

3. **Récupérer les données**
   - Les données offline sont conservées
   - Synchroniser après reconnexion

### Problèmes 2FA

#### Symptômes
- Code 2FA non accepté
- QR code ne s'affiche pas
- Application d'authentification ne fonctionne pas

#### Solutions
1. **Vérifier l'heure système**
   - Heure correcte sur l'appareil
   - Synchronisation automatique activée

2. **Régénérer le QR code**
   - Désactiver et réactiver la 2FA
   - Scanner le nouveau QR code

3. **Utiliser les codes de récupération**
   - Codes de sauvegarde fournis
   - Contacter l'administrateur

## 💾 Problèmes de Stockage

### Données perdues

#### Symptômes
- Pesées disparues
- Données non synchronisées
- Cache vide

#### Solutions
1. **Vérifier le stockage local**
   ```typescript
   // Dans la console
   indexedDB.databases()
     .then(databases => console.log('Bases de données:', databases));
   ```

2. **Récupérer depuis la synchronisation**
   - Forcer la synchronisation
   - Vérifier les données distantes

3. **Vérifier les permissions**
   - Autorisation de stockage accordée
   - Espace disque disponible

### Espace de stockage insuffisant

#### Symptômes
- Message "Espace insuffisant"
- Synchronisation échoue
- Application lente

#### Solutions
1. **Nettoyer le cache**
   ```typescript
   // Nettoyage manuel
   await offlineStorage.clearOldData();
   ```

2. **Libérer de l'espace**
   - Supprimer les anciennes données
   - Réduire la taille du cache

3. **Optimiser les données**
   - Compression des données
   - Suppression des doublons

## 🔧 Problèmes de Performance

### Application lente

#### Symptômes
- Chargement lent des pages
- Interface qui se fige
- Réponses lentes

#### Solutions
1. **Vérifier les ressources système**
   - RAM disponible
   - CPU utilisé
   - Espace disque

2. **Fermer les autres applications**
   - Fermer les onglets inutiles
   - Arrêter les applications lourdes

3. **Vider le cache**
   - Cache du navigateur
   - Cache de l'application
   - Données temporaires

### Synchronisation lente

#### Symptômes
- Sync qui prend du temps
- Timeout de synchronisation
- Données volumineuses

#### Solutions
1. **Vérifier la connexion**
   - Vitesse de connexion
   - Latence réseau
   - Stabilité de la connexion

2. **Optimiser les données**
   - Synchroniser par petits lots
   - Compresser les données
   - Filtrer les données inutiles

3. **Ajuster les paramètres**
   ```typescript
   // Réduire l'intervalle de sync
   const SYNC_INTERVAL = 2 * 60 * 1000; // 2 minutes
   ```

## 📊 Diagnostic Avancé

### Outils de Diagnostic

#### Console du Navigateur
```typescript
// Vérifier l'état de l'application
console.log('App state:', {
  isOnline: navigator.onLine,
  connection: window.connectionDetector?.isOnline(),
  offlineMode: window.offlineStorage?.getOfflineMode(),
  pendingChanges: window.syncService?.getPendingChangesCount()
});
```

#### DevTools
- **Application** → Storage → IndexedDB
- **Network** → Vérifier les requêtes
- **Console** → Logs d'erreur
- **Performance** → Profiling

#### Logs de l'Application
```typescript
// Activer les logs détaillés
localStorage.setItem('debug', 'true');
localStorage.setItem('logLevel', 'debug');
```

### Commandes de Diagnostic

#### Vérification de l'État
```typescript
// État complet de l'application
const diagnostics = {
  connection: {
    online: navigator.onLine,
    lastCheck: window.connectionDetector?.getLastChecked(),
    method: window.connectionDetector?.getMethod()
  },
  offline: {
    mode: window.offlineStorage?.getOfflineMode(),
    pendingChanges: window.syncService?.getPendingChangesCount(),
    lastSync: window.syncService?.getLastSyncTime()
  },
  storage: {
    quota: await navigator.storage.estimate(),
    databases: await indexedDB.databases()
  }
};

console.table(diagnostics);
```

#### Réinitialisation
```typescript
// Réinitialiser l'application
const resetApp = async () => {
  // Vider le cache
  await caches.delete('api-cache');
  
  // Vider IndexedDB
  await offlineStorage.clearAllData();
  
  // Redémarrer le service worker
  if ('serviceWorker' in navigator) {
    const registrations = await navigator.serviceWorker.getRegistrations();
    registrations.forEach(registration => registration.unregister());
  }
  
  // Recharger la page
  window.location.reload();
};
```

## 📞 Support Technique

### Informations à Fournir

#### Rapport de Bug
1. **Description** du problème
2. **Étapes** pour reproduire
3. **Comportement attendu** vs observé
4. **Logs** d'erreur
5. **Configuration** système
6. **Screenshots** si applicable

#### Informations Système
```typescript
// Collecter les informations système
const systemInfo = {
  userAgent: navigator.userAgent,
  platform: navigator.platform,
  language: navigator.language,
  cookieEnabled: navigator.cookieEnabled,
  onLine: navigator.onLine,
  storage: await navigator.storage.estimate(),
  connection: navigator.connection?.effectiveType
};

console.log('System info:', systemInfo);
```

### Contacts Support

#### Support Technique
- **Email** : support@pontbascule.com
- **Téléphone** : +33 1 23 45 67 89
- **Chat** : Disponible 9h-18h
- **Ticket** : Système de tickets en ligne

#### Documentation
- **Guide utilisateur** : `/docs/USER_GUIDE.md`
- **FAQ** : `/docs/FAQ.md`
- **API Reference** : `/docs/API_REFERENCE.md`
- **Changelog** : `/docs/CHANGELOG.md`

---

*Ce guide de résolution de problèmes est régulièrement mis à jour pour inclure les nouveaux problèmes rencontrés.*
