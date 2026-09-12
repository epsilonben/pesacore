#!/usr/bin/env python
"""
Script de test pour l'API de traitement du fichier retour d'agent
"""
import json
import requests
from pathlib import Path

def test_agent_return_api():
    """Teste l'API de traitement du fichier retour d'agent"""
    
    print("🧪 Test de l'API de traitement du fichier retour d'agent")
    print("=" * 60)
    
    # Charger le fichier de retour
    try:
        with open('../return_data.json', 'r', encoding='utf-8') as f:
            agent_data = json.load(f)
        print(f"✅ Fichier retour chargé: {len(agent_data)} champs")
    except Exception as e:
        print(f"❌ Erreur lors du chargement du fichier: {e}")
        return
    
    # URL de base de l'API
    base_url = "http://localhost:8000/api/v1"
    
    # 1. D'abord, récupérer la liste des ponts bascule
    print(f"\n🔍 Récupération de la liste des ponts bascule...")
    try:
        response = requests.get(f"{base_url}/pont-bascule/ponts-bascule/")
        if response.status_code == 200:
            ponts = response.json()
            print(f"✅ {len(ponts)} pont(s) bascule trouvé(s)")
            
            if ponts:
                pont = ponts[0]  # Prendre le premier pont
                pont_id = pont['id']
                pont_name = pont['name']
                print(f"🏗️ Pont sélectionné: {pont_name} (ID: {pont_id})")
                
                # 2. Afficher les informations actuelles
                print(f"\n📊 Informations actuelles du pont bascule:")
                print(f"   Nom: {pont.get('name', 'N/A')}")
                print(f"   Code: {pont.get('code', 'N/A')}")
                print(f"   URL WebSocket: {pont.get('ws_url', 'N/A')}")
                print(f"   Port: {pont.get('port', 'N/A')}")
                print(f"   IP locale: {pont.get('agent_local_ip', 'N/A')}")
                print(f"   MAC: {pont.get('agent_mac_address', 'N/A')}")
                print(f"   Hostname: {pont.get('agent_hostname', 'N/A')}")
                print(f"   Platform: {pont.get('agent_platform', 'N/A')}")
                print(f"   Version: {pont.get('agent_version', 'N/A')}")
                print(f"   Statut installation: {pont.get('agent_installation_status', 'N/A')}")
                print(f"   Statut réseau: {pont.get('agent_network_status', 'N/A')}")
                print(f"   Statut service: {pont.get('agent_service_status', 'N/A')}")
                
                # 3. Traiter le retour d'agent
                print(f"\n🔄 Traitement du retour d'agent via l'API...")
                process_url = f"{base_url}/pont-bascule/ponts-bascule/{pont_id}/process_agent_return/"
                
                response = requests.post(process_url, json=agent_data)
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ Traitement réussi!")
                    print(f"📋 Message: {result.get('message', 'N/A')}")
                    
                    # Afficher les données traitées
                    if 'processed_data' in result:
                        processed = result['processed_data']
                        print(f"📊 Données traitées:")
                        print(f"   Version: {processed.get('version', 'N/A')}")
                        print(f"   Installation complétée: {processed.get('installation_completed', 'N/A')}")
                        print(f"   Statut service: {processed.get('service_status', 'N/A')}")
                        print(f"   Nombre d'endpoints: {processed.get('endpoints_count', 'N/A')}")
                    
                    # 4. Vérifier les informations mises à jour
                    print(f"\n🔍 Vérification des informations mises à jour...")
                    response = requests.get(f"{base_url}/pont-bascule/ponts-bascule/{pont_id}/")
                    
                    if response.status_code == 200:
                        updated_pont = response.json()
                        print(f"✅ Informations mises à jour:")
                        print(f"   Nom: {updated_pont.get('name', 'N/A')}")
                        print(f"   Code: {updated_pont.get('code', 'N/A')}")
                        print(f"   URL WebSocket: {updated_pont.get('ws_url', 'N/A')}")
                        print(f"   Port: {updated_pont.get('port', 'N/A')}")
                        print(f"   IP locale: {updated_pont.get('agent_local_ip', 'N/A')}")
                        print(f"   MAC: {updated_pont.get('agent_mac_address', 'N/A')}")
                        print(f"   Hostname: {updated_pont.get('agent_hostname', 'N/A')}")
                        print(f"   Platform: {updated_pont.get('agent_platform', 'N/A')}")
                        print(f"   Version: {updated_pont.get('agent_version', 'N/A')}")
                        print(f"   Statut installation: {updated_pont.get('agent_installation_status', 'N/A')}")
                        print(f"   Statut réseau: {updated_pont.get('agent_network_status', 'N/A')}")
                        print(f"   Statut service: {updated_pont.get('agent_service_status', 'N/A')}")
                        print(f"   Dernière communication: {updated_pont.get('agent_last_communication', 'N/A')}")
                        
                        # 5. Utiliser l'endpoint de debug
                        print(f"\n🔍 Utilisation de l'endpoint de debug...")
                        debug_url = f"{base_url}/pont-bascule/ponts-bascule/{pont_id}/debug_agent_info/"
                        response = requests.get(debug_url)
                        
                        if response.status_code == 200:
                            debug_info = response.json()
                            print(f"✅ Informations de debug:")
                            print(f"   ID: {debug_info.get('id', 'N/A')}")
                            print(f"   Nom: {debug_info.get('name', 'N/A')}")
                            print(f"   Code: {debug_info.get('code', 'N/A')}")
                            
                            if 'agent_info' in debug_info:
                                agent = debug_info['agent_info']
                                print(f"   📱 Informations agent:")
                                print(f"      IP locale: {agent.get('local_ip', 'N/A')}")
                                print(f"      MAC: {agent.get('mac_address', 'N/A')}")
                                print(f"      Hostname: {agent.get('hostname', 'N/A')}")
                                print(f"      Platform: {agent.get('platform', 'N/A')}")
                                print(f"      Version: {agent.get('version', 'N/A')}")
                                print(f"      Statut installation: {agent.get('installation_status', 'N/A')}")
                                print(f"      Statut réseau: {agent.get('network_status', 'N/A')}")
                                print(f"      Statut service: {agent.get('service_status', 'N/A')}")
                                print(f"      Dernière communication: {agent.get('last_communication', 'N/A')}")
                        
                        print(f"\n🎉 Test terminé avec succès!")
                        
                    else:
                        print(f"❌ Erreur lors de la récupération des informations mises à jour: {response.status_code}")
                        print(f"📋 Réponse: {response.text}")
                        
                else:
                    print(f"❌ Erreur lors du traitement: {response.status_code}")
                    print(f"📋 Réponse: {response.text}")
                    
            else:
                print("❌ Aucun pont bascule trouvé")
                
        else:
            print(f"❌ Erreur lors de la récupération des ponts bascule: {response.status_code}")
            print(f"📋 Réponse: {response.text}")
            
    except requests.exceptions.ConnectionError:
        print("❌ Impossible de se connecter à l'API. Vérifiez que le service web est démarré.")
    except Exception as e:
        print(f"❌ Erreur lors du test: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_agent_return_api()
