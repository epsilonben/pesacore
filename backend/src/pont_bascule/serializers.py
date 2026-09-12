from rest_framework import serializers
from .models import PontBascule


class PontBasculeSerializer(serializers.ModelSerializer):
    """Serialiseur de base pour PontBascule"""
    
    class Meta:
        model = PontBascule
        fields = [
            # Champs de base
            'id', 'code', 'name', 'tenant', 'site', 'location', 'description',
            'is_default', 'status',
            
            # Configuration Scale Agent
            'ws_url', 'port', 'scale_unit', 'scale_precision', 'stability_threshold',
            
            # Configuration de reconnexion
            'reconnect_enabled', 'reconnect_max_attempts', 'reconnect_delay',
            
            # Configuration reseau
            'network_ip_address', 'network_subnet', 'network_gateway', 'network_dns',
            
            # Informations de l'agent local
            'agent_local_ip', 'agent_mac_address', 'agent_hostname', 'agent_os_info',
            'agent_platform', 'agent_python_version', 'agent_version',
            
            # Statuts de l'agent
            'agent_installation_status', 'agent_network_status', 'agent_service_status',
            
            # Configuration du service de l'agent
            'agent_service_name', 'agent_service_display_name', 'agent_service_startup_type',
            
            # Informations de securite de l'agent
            'agent_api_key', 'agent_key_generated_at', 'agent_key_length',
            
            # Informations de la balance de l'agent
            'agent_balance_connected', 'agent_balance_model', 'agent_balance_serial_number',
            'agent_balance_calibration_date', 'agent_balance_next_calibration',
            'agent_balance_port', 'agent_balance_baud_rate',
            
            # Informations de communication de l'agent
            'agent_last_communication', 'agent_api_endpoint', 'agent_websocket_endpoint',
            
            # Endpoints de l'agent
            'agent_health_endpoint', 'agent_weigh_read_endpoint', 'agent_weigh_stream_endpoint',
            
            # Informations de monitoring de l'agent
            'agent_log_level', 'agent_heartbeat_interval', 'agent_max_retries', 'agent_sync_interval',
            
            # Configuration de securite
            'api_key', 'api_secret_key', 'allowed_origins', 'require_authentication',
            
            # Calibration
            'last_calibration', 'next_calibration',
            
            # Audit
            'created_at', 'updated_at', 'created_by', 'updated_by',
            
            # Champs additionnels detectes par l'agent
            'agent_install_date', 'agent_installer_version', 'agent_detected_local_ip',
            'agent_detected_gateway', 'agent_detected_dns', 'agent_detected_subnet_mask',
            'agent_configured_local_ip', 'agent_configured_gateway', 'agent_configured_dns',
            'agent_configured_subnet_mask'
        ]
        read_only_fields = ['id', 'code', 'created_at', 'updated_at']


class PontBasculeCreateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la creation de PontBascule"""
    
    # Accepter les IDs au lieu des objets
    tenant = serializers.IntegerField(write_only=True, source='tenant_id')
    site = serializers.IntegerField(write_only=True, source='site_id')
    
    class Meta:
        model = PontBascule
        fields = [
            'name', 'tenant', 'site', 'location', 'description', 'is_default',
            'status', 'ws_url', 'port', 'scale_unit', 'scale_precision',
            'stability_threshold', 'reconnect_enabled', 'reconnect_max_attempts',
            'reconnect_delay', 'network_ip_address', 'network_subnet', 'network_gateway',
            'network_dns', 'api_key', 'allowed_origins', 'require_authentication'
        ]

    def create(self, validated_data):
        """Creer un nouveau pont bascule avec generation automatique du code et de la cle secrete"""
        pont_bascule = PontBascule.objects.create(**validated_data)
        return pont_bascule


class PontBasculeUpdateSerializer(serializers.ModelSerializer):
    """Serialiseur pour la mise a jour de PontBascule"""
    
    class Meta:
        model = PontBascule
        fields = [
            'name', 'location', 'description', 'is_default', 'status', 'ws_url',
            'port', 'scale_unit', 'scale_precision', 'stability_threshold',
            'reconnect_enabled', 'reconnect_max_attempts', 'reconnect_delay',
            'network_ip_address', 'network_subnet', 'network_gateway', 'network_dns',
            'allowed_origins', 'require_authentication', 'last_calibration',
            'next_calibration'
        ]


class PontBasculeDetailSerializer(serializers.ModelSerializer):
    """Serialiseur detaille pour PontBascule avec informations des relations"""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_code = serializers.CharField(source='tenant.code', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    site_code = serializers.CharField(source='site.code', read_only=True)
    
    class Meta:
        model = PontBascule
        fields = [
            # Champs de base
            'id', 'code', 'name', 'tenant', 'tenant_name', 'tenant_code',
            'site', 'site_name', 'site_code', 'location', 'description',
            'is_default', 'status',
            
            # Configuration Scale Agent
            'ws_url', 'port', 'scale_unit', 'scale_precision', 'stability_threshold',
            
            # Configuration de reconnexion
            'reconnect_enabled', 'reconnect_max_attempts', 'reconnect_delay',
            
            # Configuration reseau
            'network_ip_address', 'network_subnet', 'network_gateway', 'network_dns',
            
            # Informations de l'agent local
            'agent_local_ip', 'agent_mac_address', 'agent_hostname', 'agent_os_info',
            'agent_platform', 'agent_python_version', 'agent_version',
            
            # Statuts de l'agent
            'agent_installation_status', 'agent_network_status', 'agent_service_status',
            
            # Configuration du service de l'agent
            'agent_service_name', 'agent_service_display_name', 'agent_service_startup_type',
            
            # Informations de securite de l'agent
            'agent_api_key', 'agent_key_generated_at', 'agent_key_length',
            
            # Informations de la balance de l'agent
            'agent_balance_connected', 'agent_balance_model', 'agent_balance_serial_number',
            'agent_balance_calibration_date', 'agent_balance_next_calibration',
            'agent_balance_port', 'agent_balance_baud_rate',
            
            # Informations de communication de l'agent
            'agent_last_communication', 'agent_api_endpoint', 'agent_websocket_endpoint',
            
            # Endpoints de l'agent
            'agent_health_endpoint', 'agent_weigh_read_endpoint', 'agent_weigh_stream_endpoint',
            
            # Informations de monitoring de l'agent
            'agent_log_level', 'agent_heartbeat_interval', 'agent_max_retries', 'agent_sync_interval',
            
            # Configuration de securite
            'api_key', 'api_secret_key', 'allowed_origins', 'require_authentication',
            
            # Calibration
            'last_calibration', 'next_calibration',
            
            # Audit
            'created_at', 'updated_at', 'created_by', 'updated_by',
            
            # Champs additionnels detectes par l'agent
            'agent_install_date', 'agent_installer_version', 'agent_detected_local_ip',
            'agent_detected_gateway', 'agent_detected_dns', 'agent_detected_subnet_mask',
            'agent_configured_local_ip', 'agent_configured_gateway', 'agent_configured_dns',
            'agent_configured_subnet_mask'
        ]
        read_only_fields = ['id', 'code', 'created_at', 'updated_at']


class PontBasculeBySiteSerializer(serializers.ModelSerializer):
    """Serialiseur pour PontBascule avec informations completes du tenant et site"""
    
    tenant_id = serializers.IntegerField(source='tenant.id', read_only=True)
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    tenant_code = serializers.CharField(source='tenant.code', read_only=True)
    site_id = serializers.IntegerField(source='site.id', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    site_code = serializers.CharField(source='site.code', read_only=True)
    
    class Meta:
        model = PontBascule
        fields = [
            # Champs de base
            'id', 'code', 'name', 'tenant_id', 'tenant_name', 'tenant_code',
            'site_id', 'site_name', 'site_code', 'location', 'description',
            'is_default', 'status',
            
            # Configuration Scale Agent
            'ws_url', 'port', 'scale_unit', 'scale_precision', 'stability_threshold',
            
            # Configuration de reconnexion
            'reconnect_enabled', 'reconnect_max_attempts', 'reconnect_delay',
            
            # Configuration reseau
            'network_ip_address', 'network_subnet', 'network_gateway', 'network_dns',
            
            # Informations de l'agent local
            'agent_local_ip', 'agent_mac_address', 'agent_hostname', 'agent_os_info',
            'agent_platform', 'agent_python_version', 'agent_version',
            
            # Statuts de l'agent
            'agent_installation_status', 'agent_network_status', 'agent_service_status',
            
            # Configuration du service de l'agent
            'agent_service_name', 'agent_service_display_name', 'agent_service_startup_type',
            
            # Informations de securite de l'agent
            'agent_api_key', 'agent_key_generated_at', 'agent_key_length',
            
            # Informations de la balance de l'agent
            'agent_balance_connected', 'agent_balance_model', 'agent_balance_serial_number',
            'agent_balance_calibration_date', 'agent_balance_next_calibration',
            'agent_balance_port', 'agent_balance_baud_rate',
            
            # Informations de communication de l'agent
            'agent_last_communication', 'agent_api_endpoint', 'agent_websocket_endpoint',
            
            # Endpoints de l'agent
            'agent_health_endpoint', 'agent_weigh_read_endpoint', 'agent_weigh_stream_endpoint',
            
            # Informations de monitoring de l'agent
            'agent_log_level', 'agent_heartbeat_interval', 'agent_max_retries', 'agent_sync_interval',
            
            # Configuration de securite
            'api_key', 'api_secret_key', 'allowed_origins', 'require_authentication',
            
            # Calibration
            'last_calibration', 'next_calibration',
            
            # Audit
            'created_at', 'updated_at', 'created_by', 'updated_by',
            
            # Champs additionnels detectes par l'agent
            'agent_install_date', 'agent_installer_version', 'agent_detected_local_ip',
            'agent_detected_gateway', 'agent_detected_dns', 'agent_detected_subnet_mask',
            'agent_configured_local_ip', 'agent_configured_gateway', 'agent_configured_dns',
            'agent_configured_subnet_mask'
        ]
        read_only_fields = ['id', 'code', 'created_at', 'updated_at']


class PontBasculeListSerializer(serializers.ModelSerializer):
    """Serialiseur pour la liste des PontBascule avec informations de base"""
    
    tenant_name = serializers.CharField(source='tenant.name', read_only=True)
    site_name = serializers.CharField(source='site.name', read_only=True)
    
    class Meta:
        model = PontBascule
        fields = [
            'id', 'code', 'name', 'tenant_name', 'site_name', 'location',
            'is_default', 'status', 'agent_installation_status', 'agent_network_status',
            'agent_service_status', 'created_at'
        ]


class ScaleAgentReturnSerializer(serializers.Serializer):
    """Serialiseur pour traiter le retour du Scale Agent"""
    
    # Metadonnees
    version = serializers.CharField(required=False)
    metadata = serializers.DictField(required=False)
    configuration = serializers.DictField(required=False)
    agentEndpoints = serializers.DictField(required=False)
    serviceInfo = serializers.DictField(required=False)
    
    def validate(self, data):
        """Validation personnalisee des donnees"""
        if not data.get('configuration') and not data.get('metadata'):
            raise serializers.ValidationError("Les donnees de configuration ou metadonnees sont requises")
        return data


class PontBasculeAgentReturnSerializer(serializers.ModelSerializer):
    """Serialiseur pour les informations de retour d'agent mises a jour"""
    
    class Meta:
        model = PontBascule
        fields = [
            'id', 'code', 'name', 'agent_local_ip', 'agent_mac_address', 'agent_hostname',
            'agent_os_info', 'agent_installation_status', 'agent_platform',
            'agent_service_name', 'agent_service_status', 'agent_api_key',
            'agent_last_communication', 'agent_api_endpoint', 'agent_websocket_endpoint',
            'updated_at'
        ]
        read_only_fields = ['id', 'code', 'name', 'updated_at']
