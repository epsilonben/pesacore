from django.db import models
from django.conf import settings
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid
import random
import string
import base64
import secrets

class PontBascule(models.Model):
    """Modele pour les ponts bascule"""
    
    STATUS_CHOICES = [
        ('active', 'Actif'),
        ('inactive', 'Inactif'),
        ('maintenance', 'Maintenance'),
    ]
    
    # Nouveaux choix pour les informations d'agent
    INSTALLATION_STATUS_CHOICES = [
        ('installed', 'Installé'),
        ('failed', 'Échec'),
        ('updating', 'Mise à jour'),
        ('uninstalling', 'Désinstallation'),
    ]
    
    NETWORK_STATUS_CHOICES = [
        ('configured', 'Configuré'),
        ('not_configured', 'Non configuré'),
        ('error', 'Erreur'),
        ('unknown', 'Inconnu'),
    ]
    
    SERVICE_STATUS_CHOICES = [
        ('running', 'En cours'),
        ('stopped', 'Arrêté'),
        ('paused', 'En pause'),
        ('start_pending', 'Démarrage en cours'),
        ('stop_pending', 'Arrêt en cours'),
        ('ready_for_installation', 'Prêt pour installation'),
        ('unknown', 'Inconnu'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=10, unique=True, editable=False, help_text="Code unique genere automatiquement")
    name = models.CharField(max_length=200, help_text="Nom du pont bascule")
    tenant = models.ForeignKey('sitesmgmt.Tenant', on_delete=models.CASCADE, related_name='ponts_bascule')
    site = models.ForeignKey('sitesmgmt.Site', on_delete=models.CASCADE, related_name='ponts_bascule')
    location = models.CharField(max_length=500, blank=True, null=True, help_text="Localisation du pont bascule")
    description = models.TextField(blank=True, null=True, help_text="Description detaillee")
    is_default = models.BooleanField(default=False, help_text="Indique si c'est le pont par defaut pour le site")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    
    # Configuration Scale Agent
    ws_url = models.CharField(max_length=500, default='ws://127.0.0.1:9091/weigh/stream', help_text="URL WebSocket pour la connexion à l'agent")
    port = models.IntegerField(default=9090, validators=[MinValueValidator(1), MaxValueValidator(65535)], help_text="Port HTTP pour les endpoints REST")
    port_ws = models.IntegerField(default=9091, validators=[MinValueValidator(1), MaxValueValidator(65535)], help_text="Port WebSocket pour le streaming en temps réel")
    scale_unit = models.CharField(max_length=10, default='kg', choices=[('kg', 'Kilogrammes'), ('lb', 'Livres'), ('t', 'Tonnes')])
    scale_precision = models.IntegerField(default=2, validators=[MinValueValidator(0), MaxValueValidator(6)])
    stability_threshold = models.DecimalField(max_digits=6, decimal_places=4, default=0.0100)
    
    # Configuration de reconnexion
    reconnect_enabled = models.BooleanField(default=True)
    reconnect_max_attempts = models.IntegerField(default=5, validators=[MinValueValidator(0), MaxValueValidator(20)])
    reconnect_delay = models.IntegerField(default=1000, validators=[MinValueValidator(100)])
    
    # Configuration reseau
    network_ip_address = models.GenericIPAddressField(default='127.0.0.1')
    network_subnet = models.GenericIPAddressField(default='255.255.255.0')
    network_gateway = models.GenericIPAddressField(default='192.168.1.1')
    network_dns = models.GenericIPAddressField(default='8.8.8.8')
    
    # Informations retournees par l'agent local (anciennement dans PontBasculeAgentReturn)
    agent_local_ip = models.GenericIPAddressField(blank=True, null=True)
    agent_mac_address = models.CharField(max_length=17, blank=True, null=True)
    agent_hostname = models.CharField(max_length=200, blank=True, null=True)
    agent_os_info = models.CharField(max_length=200, blank=True, null=True)
    
    # Informations d'installation de l'agent
    agent_install_date = models.DateTimeField(blank=True, null=True)
    agent_installer_version = models.CharField(max_length=50, blank=True)
    agent_installation_status = models.CharField(max_length=20, choices=INSTALLATION_STATUS_CHOICES, default='installed')
    
    # Informations systeme de l'agent
    agent_platform = models.CharField(max_length=50, blank=True)
    agent_python_version = models.CharField(max_length=20, blank=True)
    
    # Configuration reseau detectee par l'agent
    agent_detected_local_ip = models.GenericIPAddressField(blank=True, null=True)
    agent_detected_gateway = models.GenericIPAddressField(blank=True, null=True)
    agent_detected_dns = models.GenericIPAddressField(blank=True, null=True)
    agent_detected_subnet_mask = models.CharField(max_length=15, blank=True)
    
    # Configuration reseau configuree par l'agent
    agent_configured_local_ip = models.GenericIPAddressField(blank=True, null=True)
    agent_configured_gateway = models.GenericIPAddressField(blank=True, null=True)
    agent_configured_dns = models.GenericIPAddressField(blank=True, null=True)
    agent_configured_subnet_mask = models.CharField(max_length=15, blank=True)
    
    # Statut reseau de l'agent
    agent_network_status = models.CharField(max_length=20, choices=NETWORK_STATUS_CHOICES, default='unknown')
    
    # Configuration du service de l'agent
    agent_service_name = models.CharField(max_length=100, blank=True)
    agent_service_display_name = models.CharField(max_length=200, blank=True)
    agent_service_startup_type = models.CharField(max_length=20, blank=True)
    agent_service_status = models.CharField(
        max_length=25,  # Augmente de 20 a 25 pour accommoder "ready_for_installation"
        choices=SERVICE_STATUS_CHOICES,
        default='unknown',
        verbose_name='Statut du service'
    )
    
    # Informations de securite de l'agent
    agent_api_key = models.CharField(max_length=128, blank=True)
    agent_key_generated_at = models.DateTimeField(blank=True, null=True)
    agent_key_length = models.IntegerField(default=0)
    
    # Informations de la balance de l'agent
    agent_balance_connected = models.BooleanField(default=False)
    agent_balance_model = models.CharField(max_length=100, blank=True)
    agent_balance_serial_number = models.CharField(max_length=100, blank=True)
    agent_balance_calibration_date = models.DateField(blank=True, null=True)
    agent_balance_next_calibration = models.DateField(blank=True, null=True)
    agent_balance_port = models.CharField(max_length=50, blank=True)
    agent_balance_baud_rate = models.CharField(max_length=20, blank=True)
    
    # Informations de communication de l'agent
    agent_last_communication = models.DateTimeField(blank=True, null=True)
    agent_api_endpoint = models.URLField(blank=True)
    agent_websocket_endpoint = models.URLField(blank=True)
    
    # Endpoints de l'agent (nouveaux champs)
    agent_health_endpoint = models.URLField(blank=True, help_text="Endpoint de santé de l'agent")
    agent_weigh_read_endpoint = models.URLField(blank=True, help_text="Endpoint de lecture de poids")
    agent_weigh_stream_endpoint = models.URLField(blank=True, help_text="Endpoint de streaming de poids")
    
    # Version de l'agent
    agent_version = models.CharField(max_length=20, blank=True, help_text="Version de l'agent")
    
    # Informations de monitoring de l'agent
    agent_log_level = models.CharField(max_length=10, default='INFO')
    agent_heartbeat_interval = models.IntegerField(default=30)
    agent_max_retries = models.IntegerField(default=3)
    agent_sync_interval = models.IntegerField(default=2)
    
    # Configuration de securite
    api_key = models.CharField(max_length=255, blank=True, null=True)
    api_secret_key = models.CharField(max_length=255, blank=True, null=True, help_text="Cle secrete pour authentifier les donnees de l'agent local")
    allowed_origins = models.JSONField(default=list, blank=True)
    require_authentication = models.BooleanField(default=True)
    
    # Calibration
    last_calibration = models.DateTimeField(blank=True, null=True)
    next_calibration = models.DateTimeField(blank=True, null=True)
    
    # Audit
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='ponts_bascule_created')
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='ponts_bascule_updated')
    
    class Meta:
        db_table = 'pont_bascule_pontbascule'
        verbose_name = 'Pont Bascule'
        verbose_name_plural = 'Ponts Bascule'
        ordering = ['site', 'name']
        unique_together = [['site', 'is_default']]  # Un seul pont par defaut par site
        
    def __str__(self):
        try:
            site_name = self.site.name if self.site else "Site inconnu"
            return f"{self.name} ({self.code}) - {site_name}"
        except:
            return f"{self.name} ({self.code})"
    
    def save(self, *args, **kwargs):
        # Generer le code unique si c'est une nouvelle instance
        if not self.code:
            self.code = self.generate_unique_code()
        
        # Generer la cle secrete si c'est une nouvelle instance
        if not self.api_secret_key:
            self.api_secret_key = self.generate_api_secret_key()
        
        # Si ce pont devient le par defaut, desactiver les autres du meme site
        if self.is_default:
            PontBascule.objects.filter(site=self.site, is_default=True).exclude(pk=self.pk).update(is_default=False)
        
        super().save(*args, **kwargs)
    
    def generate_unique_code(self):
        """Genere un code unique de 6 chiffres"""
        while True:
            code = ''.join(random.choices(string.digits, k=6))
            if not PontBascule.objects.filter(code=code).exists():
                return code
    
    def generate_api_secret_key(self):
        """Genere une cle secrete pour l'authentification de l'agent"""
        # Generer 32 bytes aleatoires (256 bits)
        random_bytes = secrets.token_bytes(32)
        # Encoder en base64 pour une utilisation facile
        secret_key = base64.urlsafe_b64encode(random_bytes).decode('utf-8')
        return secret_key
    
    def reset_api_secret_key(self):
        """Reinitialise la cle secrete d'API"""
        self.api_secret_key = self.generate_api_secret_key()
        self.save(update_fields=['api_secret_key'])
        return self.api_secret_key
    
    def verify_agent_signature(self, data, signature):
        """Verifie la signature des donnees envoyees par l'agent"""
        import hmac
        import hashlib
        
        # Creer la signature attendue
        expected_signature = hmac.new(
            self.api_secret_key.encode('utf-8'),
            data.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        return hmac.compare_digest(signature, expected_signature)
    
    @property
    def scale_agent_config(self):
        """Retourne la configuration complete du Scale Agent"""
        return {
            'wsUrl': self.ws_url,
            'port': self.port,
            'pontBasculeName': self.name,
            'siteId': str(self.site.id),
            'pontBasculeId': str(self.id),
            'reconnect': {
                'enabled': self.reconnect_enabled,
                'maxAttempts': self.reconnect_max_attempts,
                'delay': self.reconnect_delay,
            },
            'scale': {
                'unit': self.scale_unit,
                'precision': self.scale_precision,
                'stabilityThreshold': float(self.stability_threshold),
            },
        }
    
    @property
    def network_config(self):
        """Retourne la configuration reseau"""
        return {
            'ipAddress': self.network_ip_address,
            'subnet': self.network_subnet,
            'gateway': self.network_gateway,
            'dns': self.network_dns,
            'localIp': self.agent_local_ip,
            'macAddress': self.agent_mac_address,
            'hostname': self.agent_hostname,
            'osInfo': self.agent_os_info,
        }
    
    @property
    def security_config(self):
        """Retourne la configuration de securite"""
        return {
            'apiKey': self.api_key or '',
            'apiSecretKey': self.api_secret_key or '',
            'allowedOrigins': self.allowed_origins or [],
            'requireAuthentication': self.require_authentication,
        }
    
    def get_default_for_site(self):
        """Retourne le pont par defaut pour ce site"""
        return PontBascule.objects.filter(site=self.site, is_default=True).first()
    
    def set_as_default(self):
        """Definit ce pont comme pont par defaut pour le site"""
        # Desactiver les autres ponts du site
        PontBascule.objects.filter(site=self.site).update(is_default=False)
        # Activer ce pont
        self.is_default = True
        self.save()
    
    def update_agent_info(self, agent_data):
        """Met a jour les informations de l'agent local"""
        if 'networkInfo' in agent_data:
            network_info = agent_data['networkInfo']
            self.agent_local_ip = network_info.get('localIp')
            self.agent_mac_address = network_info.get('macAddress')
            self.agent_hostname = network_info.get('hostname')
            self.agent_os_info = network_info.get('osInfo')
            self.save()

    def process_agent_return(self, agent_data):
        """Traite les donnees de retour de l'agent local"""
        from django.utils import timezone
        
        print(f"🔍 Traitement du retour d'agent pour {self.name}")
        print(f"📊 Données reçues: {agent_data}")
        
        # Traiter les metadonnees
        if 'metadata' in agent_data:
            metadata = agent_data['metadata']
            self.agent_version = agent_data.get('version', '')
            
            # Verifier que le pont bascule correspond
            if metadata.get('pont_bascule_id'):
                received_id = str(metadata['pont_bascule_id'])
                if received_id != str(self.id):
                    print(f"⚠️ ID du pont bascule ne correspond pas: recu {received_id}, attendu {self.id}")
                    return False
            
            # Mettre a jour la date d'installation si necessaire
            if metadata.get('installation_completed') and not self.agent_install_date:
                self.agent_install_date = timezone.now()
                self.agent_installation_status = 'installed'
        
        # Traiter la configuration
        if 'configuration' in agent_data:
            config = agent_data['configuration']
            
            # Mettre a jour les informations de base
            if config.get('pontBasculeName'):
                self.name = config['pontBasculeName']
            if config.get('pontBasculeCode'):
                self.code = config['pontBasculeCode']
            
            # Configuration reseau
            if 'network' in config:
                network = config['network']
                if network.get('ipAddress'):
                    self.network_ip_address = network['ipAddress']
                if network.get('hostname'):
                    self.agent_hostname = network['hostname']
                if network.get('macAddress') and network['macAddress'] != 'N/A':
                    self.agent_mac_address = network['macAddress']
            
            # Configuration WebSocket et port
            if config.get('wsUrl'):
                self.ws_url = config['wsUrl']
            if config.get('port'):
                self.port = config['port']
            
            # Configuration de securite
            if 'security' in config:
                security = config['security']
                if security.get('apiKey'):
                    self.api_key = security['apiKey']
                if security.get('requireAuthentication') is not None:
                    self.require_authentication = security['requireAuthentication']
            
            # Informations systeme
            if 'system' in config:
                system = config['system']
                if system.get('platform'):
                    self.agent_platform = system['platform']
                if system.get('status'):
                    # Mapper le statut systeme vers le statut d'installation
                    if system['status'] == 'installed':
                        self.agent_installation_status = 'installed'
                        if not self.agent_install_date:
                            self.agent_install_date = timezone.now()
        
        # Traiter les endpoints de l'agent
        if 'agentEndpoints' in agent_data:
            endpoints = agent_data['agentEndpoints']
            if endpoints.get('health'):
                self.agent_health_endpoint = endpoints['health']
            if endpoints.get('weighRead'):
                self.agent_weigh_read_endpoint = endpoints['weighRead']
            if endpoints.get('weighStream'):
                self.agent_weigh_stream_endpoint = endpoints['weighStream']
        
        # Traiter les informations du service
        if 'serviceInfo' in agent_data:
            service_info = agent_data['serviceInfo']
            if service_info.get('serviceName'):
                self.agent_service_name = service_info['serviceName']
            if service_info.get('status'):
                self.agent_service_status = service_info['status']
            if service_info.get('port'):
                # Mettre a jour le port si different
                if self.port != service_info['port']:
                    self.port = service_info['port']
        
        # Mettre a jour la date de derniere communication
        self.agent_last_communication = timezone.now()
        
        # Sauvegarder les modifications
        try:
            self.save()
            print(f"✅ Pont bascule {self.name} mis a jour avec succes")
            return True
        except Exception as e:
            print(f"❌ Erreur lors de la sauvegarde: {e}")
            return False
    
    def get_network_info_summary(self):
        """Retourne un resume des informations reseau (anciennement dans PontBasculeAgentReturn)"""
        detected = f"IP: {self.agent_detected_local_ip or 'N/A'}, MAC: {self.agent_mac_address or 'N/A'}"
        configured = f"IP: {self.agent_configured_local_ip or 'N/A'}, Gateway: {self.agent_configured_gateway or 'N/A'}"
        return {
            'detected': detected,
            'configured': configured,
            'status': self.agent_network_status
        }
    
    def get_balance_info_summary(self):
        """Retourne un resume des informations de la balance (anciennement dans PontBasculeAgentReturn)"""
        return {
            'connected': self.agent_balance_connected,
            'model': self.agent_balance_model or 'N/A',
            'port': self.agent_balance_port or 'N/A',
            'calibration': {
                'last': self.agent_balance_calibration_date,
                'next': self.agent_balance_next_calibration
            }
        }
