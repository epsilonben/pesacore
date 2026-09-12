# Exemple de Fichier de Retour de l'Agent Local

## Format JSON Requis

L'agent local doit générer un fichier JSON avec la structure suivante :

```json
{
  "networkInfo": {
    "localIp": "192.168.1.100",
    "macAddress": "00:1B:44:11:3A:B7",
    "hostname": "SCALE-AGENT-001",
    "osInfo": "Windows 10 Pro 21H2"
  },
  "connectionStatus": {
    "websocketConnected": true,
    "lastConnection": "2025-08-26T10:30:00Z",
    "uptime": 3600
  },
  "scaleStatus": {
    "connected": true,
    "lastReading": 1250.50,
    "unit": "kg",
    "stability": true
  },
  "timestamp": "2025-08-26T10:30:00Z",
  "agentVersion": "1.0.0"
}
```

## Description des Champs

### networkInfo
- **localIp** : Adresse IP locale de l'agent
- **macAddress** : Adresse MAC de l'interface réseau
- **hostname** : Nom de la machine
- **osInfo** : Informations sur le système d'exploitation

### connectionStatus
- **websocketConnected** : Statut de la connexion WebSocket
- **lastConnection** : Horodatage de la dernière connexion
- **uptime** : Temps de fonctionnement en secondes

### scaleStatus
- **connected** : Statut de connexion à la balance
- **lastReading** : Dernière lecture de poids
- **unit** : Unité de mesure
- **stability** : Indique si la balance est stable

### Informations générales
- **timestamp** : Horodatage de génération du fichier
- **agentVersion** : Version de l'agent local

## Instructions pour l'Agent Local

1. **Lire le fichier de configuration** téléchargé depuis la plateforme
2. **Utiliser le code de déchiffrement** pour extraire les paramètres
3. **Configurer la connexion** WebSocket avec les paramètres extraits
4. **Se connecter à la balance** locale
5. **Générer le fichier de retour** avec les informations actuelles
6. **Sauvegarder le fichier** pour upload sur la plateforme

## Exemple Python pour l'Agent

```python
import json
import socket
import platform
import time
from datetime import datetime

def get_network_info():
    """Récupère les informations réseau"""
    hostname = socket.gethostname()
    local_ip = socket.gethostbyname(hostname)
    
    # Note: La récupération de l'adresse MAC nécessite des bibliothèques spécifiques
    mac_address = "00:1B:44:11:3A:B7"  # À adapter selon l'OS
    
    os_info = f"{platform.system()} {platform.release()}"
    
    return {
        "localIp": local_ip,
        "macAddress": mac_address,
        "hostname": hostname,
        "osInfo": os_info
    }

def get_connection_status():
    """Simule le statut de connexion"""
    return {
        "websocketConnected": True,
        "lastConnection": datetime.utcnow().isoformat() + "Z",
        "uptime": int(time.time())
    }

def get_scale_status():
    """Simule le statut de la balance"""
    return {
        "connected": True,
        "lastReading": 1250.50,
        "unit": "kg",
        "stability": True
    }

def generate_return_file():
    """Génère le fichier de retour"""
    return {
        "networkInfo": get_network_info(),
        "connectionStatus": get_connection_status(),
        "scaleStatus": get_scale_status(),
        "timestamp": datetime.utcnow().isoformat() + "Z",
        "agentVersion": "1.0.0"
    }

# Générer et sauvegarder le fichier
if __name__ == "__main__":
    config_data = generate_return_file()
    
    with open("agent_return_config.json", "w") as f:
        json.dump(config_data, f, indent=2)
    
    print("Fichier de retour généré: agent_return_config.json")
```

## Validation

Le fichier sera validé par la plateforme selon ces critères :
- Format JSON valide
- Champs obligatoires présents
- Types de données corrects
- Horodatage récent (moins de 24h)

## Dépannage

Si le fichier est rejeté :
1. Vérifier la syntaxe JSON
2. S'assurer que tous les champs obligatoires sont présents
3. Vérifier que les types de données sont corrects
4. Regénérer le fichier avec des données à jour
