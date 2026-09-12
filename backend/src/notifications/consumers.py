"""
Consumers WebSocket pour les notifications en temps réel.
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth.models import AnonymousUser
from django.contrib.auth import get_user_model
import jwt
from django.conf import settings

User = get_user_model()

class NotificationConsumer(AsyncWebsocketConsumer):
    """Consumer WebSocket pour les notifications en temps réel."""
    
    async def connect(self):
        """Gère la connexion WebSocket."""
        self.user_id = self.scope['url_route']['kwargs']['user_id']
        self.room_group_name = f'notifications_{self.user_id}'
        
        # Vérifier l'authentification via token
        token = self.scope.get('query_string', b'').decode('utf-8')
        if 'token=' in token:
            token = token.split('token=')[1].split('&')[0]
            if await self.verify_token(token):
                # Accepter la connexion
                await self.channel_layer.group_add(
                    self.room_group_name,
                    self.channel_name
                )
                await self.accept()
                print(f"🔔 WebSocket connecté pour l'utilisateur {self.user_id}")
            else:
                await self.close()
        else:
            await self.close()
    
    async def disconnect(self, close_code):
        """Gère la déconnexion WebSocket."""
        if hasattr(self, 'room_group_name'):
            await self.channel_layer.group_discard(
                self.room_group_name,
                self.channel_name
            )
        print(f"🔔 WebSocket déconnecté pour l'utilisateur {self.user_id}")
    
    async def receive(self, text_data):
        """Reçoit un message du client."""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'ping':
                await self.send(text_data=json.dumps({
                    'type': 'pong'
                }))
        except json.JSONDecodeError:
            pass
    
    async def notification_message(self, event):
        """Envoie une notification au client."""
        message = event['message']
        await self.send(text_data=json.dumps({
            'type': 'notification',
            'notification': message
        }))
    
    @database_sync_to_async
    def verify_token(self, token):
        """Vérifie le token JWT."""
        try:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=['HS256'])
            user_id = payload.get('user_id')
            return str(user_id) == str(self.user_id)
        except jwt.ExpiredSignatureError:
            return False
        except jwt.InvalidTokenError:
            return False
        except Exception:
            return False
