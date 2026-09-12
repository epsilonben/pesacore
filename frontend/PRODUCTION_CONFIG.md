# Configuration des URLs en Production

## 🌐 URLs de Production

### API Backend
- **URL API** : `https://api.pesacore.app/api/v1`
- **URL WebSocket** : `wss://api.pesacore.app/ws`

### Configuration Automatique

Le système détecte automatiquement l'environnement :

#### En Production (`npm run build`)
- **API** : `https://api.pesacore.app/api/v1`
- **WebSocket** : `wss://api.pesacore.app/ws`

#### En Développement (`npm run dev`)
- **API** : `http://localhost:8000/api/v1` (ou `VITE_API_BASE_URL`)
- **WebSocket** : `ws://localhost:8000` (ou `VITE_WS_URL`)

## 🔧 Configuration Personnalisée

Si vous voulez personnaliser les URLs, vous pouvez :

1. **Créer un fichier `.env.local`** dans le dossier `frontend/` :
```bash
VITE_API_BASE_URL=https://votre-api.com/api/v1
VITE_WS_URL=wss://votre-websocket.com
```

2. **Modifier le fichier `src/config/environment.ts`** pour vos besoins spécifiques.

## 📝 Notes Importantes

- **HTTPS/WSS** : En production, utilisez toujours `https://` pour l'API et `wss://` pour WebSocket
- **CORS** : Assurez-vous que votre serveur backend autorise les requêtes depuis votre domaine frontend
- **Certificats SSL** : Vérifiez que les certificats SSL sont valides pour votre domaine

## 🚀 Déploiement

Pour déployer en production :

```bash
# Build pour la production
npm run build

# Les URLs seront automatiquement configurées pour la production
```
