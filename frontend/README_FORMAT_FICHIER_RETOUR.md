# Format des Fichiers de l'Agent

## Vue d'ensemble

Le système accepte deux types de fichiers JSON de l'agent local :

1. **Fichier de Configuration** : Fichier envoyé par le système à l'agent
2. **Fichier de Retour d'État** : Fichier de statut envoyé par l'agent au système

## 1. Fichier de Configuration (Envoyé à l'Agent)

### Structure JSON

```json
{
  "version": "1.0.0",
  "metadata": {
    "generated_at": "string (ISO 8601)",
    "pont_bascule_id": "string (UUID)",
    "site_id": number,
    "tenant_id": number,
    "installation_completed": boolean
  },
  "configuration": {
    "pontBasculeId": "string (UUID)",
    "pontBasculeName": "string",
    "pontBasculeCode": "string",
    "tenantId": number,
    "tenantName": "string",
    "tenantCode": "string",
    "siteId": number,
    "siteName": "string",
    "siteCode": "string",
    "wsUrl": "string",
    "port": number,
    "network": {
      "ipAddress": "string",
      "macAddress": "string",
      "hostname": "string"
    },
    "security": {
      "apiKey": "string",
      "requireAuthentication": boolean
    },
    "system": {
      "status": "string",
      "platform": "string"
    }
  },
  "agentEndpoints": {
    "health": "string (URL)",
    "weighRead": "string (URL)",
    "weighStream": "string (WebSocket URL)"
  },
  "serviceInfo": {
    "serviceName": "string",
    "status": "string",
    "port": number
  }
}
```

### Description des Champs

- **version** : Version du format de fichier
- **metadata** : Métadonnées de génération et identification
- **configuration** : Configuration complète du pont bascule
- **agentEndpoints** : Endpoints de l'agent pour la communication
- **serviceInfo** : Informations sur le service de l'agent

## 2. Fichier de Retour d'État (Envoyé par l'Agent)

### Structure JSON

```json
{
  "networkInfo": {
    "localIp": "string",
    "macAddress": "string", 
    "hostname": "string",
    "osInfo": "string"
  },
  "connectionStatus": {
    "websocketConnected": boolean,
    "lastConnection": "string (ISO 8601)",
    "uptime": number
  },
  "scaleStatus": {
    "connected": boolean,
    "lastReading": number,
    "unit": "string",
    "stability": boolean
  },
  "timestamp": "string (ISO 8601)",
  "agentVersion": "string"
}
```

### Description des Champs

- **networkInfo** : Informations réseau de l'agent
- **connectionStatus** : État des connexions WebSocket
- **scaleStatus** : État de la balance et dernières lectures
- **timestamp** : Horodatage de génération du rapport
- **agentVersion** : Version de l'agent local

## Détection Automatique

Le système détecte automatiquement le type de fichier basé sur sa structure :

- **Fichier de Configuration** : Contient `version`, `metadata`, `configuration`
- **Fichier de Retour d'État** : Contient `networkInfo`, `connectionStatus`, `scaleStatus`

## Validation

### Fichier de Configuration
- Structure de base (version, metadata, configuration)
- Métadonnées complètes et types corrects
- Configuration du pont bascule valide

### Fichier de Retour d'État
- Tous les champs requis présents
- Types de données corrects (boolean, number, string)
- Format de dates ISO 8601

## Exemples de Fichiers

### Configuration d'Agent
- **`exemple_fichier_configuration_agent.json`** : Modèle de configuration

### Retour d'État
- **`exemple_fichier_retour_agent.json`** : Modèle de retour d'état

## Utilisation

1. **Télécharger l'exemple approprié** selon vos besoins
2. **Adapter les valeurs** à votre environnement
3. **Uploader le fichier** - le système détectera automatiquement le type
4. **Recevoir des messages d'erreur détaillés** en cas de problème

## Erreurs Courantes

1. **Champs manquants** : Tous les champs requis doivent être présents
2. **Types incorrects** : Vérifiez les types boolean, number, string
3. **Format de date** : Utilisez le format ISO 8601
4. **JSON malformé** : Vérifiez la syntaxe JSON
5. **Structure non reconnue** : Assurez-vous que le fichier correspond à l'un des deux formats
