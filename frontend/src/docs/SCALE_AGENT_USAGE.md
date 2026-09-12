# Guide d'Utilisation du Scale Agent Frontend

## 🎯 **Vue d'ensemble**

Ce système permet la communication directe entre le frontend React et le Scale Agent local installé sur la machine de la balance. Il gère automatiquement la connexion WebSocket, la capture de poids en temps réel, et les commandes de contrôle.

## 🏗️ **Architecture**

```
[Balance] → [Scale Agent Local] ←→ [Frontend React] (WebSocket Direct)
                ↓
            [API Django] ←→ [Base de Données]
```

## 📦 **Installation des Packages**

```bash
npm install websocket @types/websocket
```

## 🔧 **Configuration**

### **1. Configuration par Site et Pont Bascule**

Chaque site peut avoir plusieurs ponts bascule, chacun avec sa propre configuration Scale Agent :

```typescript
interface PontBascule {
  id: string;
  name: string;
  siteId: string;
  scaleAgentConfig: ScaleAgentConfig;
  status: 'active' | 'inactive' | 'maintenance';
}
```

### **2. Configuration du Scale Agent**

```typescript
interface ScaleAgentConfig {
  wsUrl: string;           // ex: 'ws://127.0.0.1:9090/weight'
  port: number;            // ex: 9090
  pontBasculeName: string; // ex: 'Pont Bascule Principal'
  siteId: string;          // ID du site
  pontBasculeId: string;   // ID du pont bascule
  reconnect: {
    enabled: boolean;       // Reconnexion automatique
    maxAttempts: number;    // Nombre max de tentatives
    delay: number;          // Délai entre tentatives (ms)
  };
  scale: {
    unit: string;           // Unité de mesure (kg, lb, etc.)
    precision: number;      // Nombre de décimales
    stabilityThreshold: number; // Seuil de stabilité
  };
}
```

## 🚀 **Utilisation**

### **1. Hook React Principal**

```typescript
import { useScaleAgent } from '../hooks/useScaleAgent';

const MyComponent = () => {
  const {
    isConnected,
    currentWeight,
    error,
    pontsBascule,
    selectedPontBascule,
    connect,
    disconnect,
    refreshWeight,
    tare,
    calibrate,
    changePontBascule
  } = useScaleAgent('site-id', 'pont-bascule-id');

  // Utilisation...
};
```

### **2. Composant WeightCapture**

```typescript
import { WeightCapture } from '../components/WeightCapture';

const PeseePage = () => {
  const handleWeightCaptured = (weight: WeightData) => {
    console.log('Poids capturé:', weight.weight, weight.unit);
    // Sauvegarder le poids...
  };

  return (
    <WeightCapture
      siteId="site-123"
      pontBasculeId="pont-456"
      onWeightCaptured={handleWeightCaptured}
      mode="gross" // ou 'tare' ou 'auto'
    />
  );
};
```

### **3. Service Direct**

```typescript
import { scaleAgentService } from '../services/scaleAgentService';

// Connexion
await scaleAgentService.connect(config);

// Écouter les événements
scaleAgentService.on('weight_data', (weight) => {
  console.log('Nouveau poids:', weight);
});

scaleAgentService.on('connected', () => {
  console.log('Connecté au Scale Agent');
});

scaleAgentService.on('error', (error) => {
  console.error('Erreur:', error);
});
```

## 📡 **Événements WebSocket**

### **Événements émis par le Scale Agent**

- `weight_data` : Nouvelles données de poids
- `command_response` : Réponse à une commande
- `error` : Erreur survenue
- `info` : Informations générales

### **Événements émis par le Frontend**

- `connected` : Connexion établie
- `disconnected` : Connexion fermée
- `connection_error` : Erreur de connexion
- `status_changed` : Changement de statut

## 🎮 **Commandes Disponibles**

### **1. Rafraîchir le Poids**

```typescript
await scaleAgentService.sendCommand({ action: 'refresh' });
```

### **2. Effectuer une Tare**

```typescript
await scaleAgentService.sendCommand({ action: 'tare' });
```

### **3. Calibrer la Balance**

```typescript
await scaleAgentService.sendCommand({ action: 'calibrate' });
```

### **4. Ping de Test**

```typescript
await scaleAgentService.sendCommand({ action: 'ping' });
```

### **5. Informations Appareil**

```typescript
await scaleAgentService.sendCommand({ action: 'get_info' });
```

## 🔄 **Gestion des Reconnexions**

Le système gère automatiquement les reconnexions en cas de perte de connexion :

```typescript
const config: ScaleAgentConfig = {
  // ... autres configs
  reconnect: {
    enabled: true,        // Activer la reconnexion
    maxAttempts: 5,       // 5 tentatives maximum
    delay: 1000,          // 1 seconde entre tentatives
  }
};
```

## 📊 **Données de Poids**

### **Structure des Données**

```typescript
interface WeightData {
  weight: number;         // Poids mesuré
  unit: string;           // Unité (kg, lb, etc.)
  stable: boolean;        // Poids stable ou instable
  timestamp: string;      // Timestamp ISO
  device: string;         // Nom de l'appareil
  status: 'ok' | 'error' | 'unstable';
  error?: string;         // Message d'erreur si applicable
}
```

### **Exemple de Données**

```json
{
  "weight": 25000.50,
  "unit": "kg",
  "stable": true,
  "timestamp": "2025-01-27T10:30:00.000Z",
  "device": "Mettler-Toledo-XYZ",
  "status": "ok"
}
```

## 🛠️ **Dépannage**

### **1. Problèmes de Connexion**

- Vérifier que le Scale Agent est démarré
- Vérifier le port et l'URL WebSocket
- Vérifier les pare-feu locaux
- Vérifier les logs du Scale Agent

### **2. Poids Non Reçus**

- Vérifier la connexion WebSocket
- Vérifier que la balance est active
- Vérifier les paramètres de stabilité
- Utiliser la commande `refresh`

### **3. Erreurs de Commande**

- Vérifier que la connexion est établie
- Vérifier les permissions de l'appareil
- Vérifier les logs d'erreur
- Redémarrer le Scale Agent si nécessaire

## 🔒 **Sécurité**

### **1. Connexion Locale**

- Le Scale Agent n'écoute que sur localhost (127.0.0.1)
- Pas d'exposition sur l'interface réseau externe
- Communication WebSocket sécurisée localement

### **2. Authentification**

- Authentification via l'API Django
- Vérification des permissions par site
- Logs d'audit des opérations

## 📈 **Performance**

### **1. Latence**

- **WebSocket direct** : ~10-50ms
- **Mise à jour automatique** : Toutes les 100ms
- **Reconnexion** : < 5 secondes

### **2. Optimisations**

- Cache local des configurations
- Reconnexion intelligente
- Gestion des timeouts
- Nettoyage automatique des ressources

## 🚀 **Évolutions Futures**

### **1. Fonctionnalités Prévues**

- Support multi-balances simultanées
- Synchronisation avec le cloud
- Notifications push en temps réel
- Historique des mesures
- Métriques de performance

### **2. Intégrations**

- Système de notifications
- Export des données
- API REST pour les tiers
- Interface d'administration avancée

## 📞 **Support**

Pour toute question ou problème :

1. Vérifier la documentation
2. Consulter les logs de la console
3. Tester la connexion WebSocket
4. Contacter l'équipe technique

---

**Note** : Ce système est conçu pour fonctionner avec le Scale Agent local. Assurez-vous que l'agent est correctement installé et configuré sur la machine de la balance avant d'utiliser le frontend.
