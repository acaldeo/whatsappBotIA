# adapters/messenger_adapter.py - Adaptador para Facebook Messenger
from fastapi import APIRouter, HTTPException
from datetime import datetime
import requests
from typing import Dict, Any

from models.unified_models import UnifiedMessage, UnifiedResponse

router = APIRouter()

class MessengerAdapter:
    """
    Adaptador para Facebook Messenger que convierte mensajes específicos del canal
    al formato unificado y viceversa.
    """
    
    def __init__(self):
        self.channel = "messenger"
        self.api_url = "http://localhost:8000/events/message"
        self.page_access_token = "YOUR_PAGE_ACCESS_TOKEN"  # Configurar en producción
        self.verify_token = "YOUR_VERIFY_TOKEN"
    
    def convert_to_unified(self, webhook_payload: Dict[str, Any], api_key: str) -> UnifiedMessage:
        """
        Convierte payload de Messenger a UnifiedMessage.
        Formato esperado: {"entry": [{"messaging": [{"sender": {"id": "123"}, "message": {"text": "hola"}}]}]}
        """
        entries = webhook_payload.get("entry", [])
        if not entries:
            raise ValueError("No entries in Messenger payload")
        
        messaging = entries[0].get("messaging", [])
        if not messaging:
            raise ValueError("No messaging in Messenger payload")
        
        message_event = messaging[0]
        sender_id = message_event.get("sender", {}).get("id", "")
        message_text = message_event.get("message", {}).get("text", "")
        
        if not sender_id or not message_text:
            raise ValueError("Invalid Messenger payload: missing sender or message")
        
        return UnifiedMessage(
            sender_id=sender_id,
            channel=self.channel,
            message=message_text,
            timestamp=datetime.utcnow(),
            raw_payload=webhook_payload
        )
    
    def convert_from_unified(self, response: UnifiedResponse, sender_id: str) -> Dict[str, Any]:
        """
        Convierte UnifiedResponse a formato específico de Messenger.
        """
        return {
            "recipient": {"id": sender_id},
            "message": {"text": response.reply_text}
        }
    
    def send_message(self, sender_id: str, message: str) -> bool:
        """
        Envía mensaje por Messenger usando Graph API.
        """
        try:
            url = f"https://graph.facebook.com/v18.0/me/messages"
            payload = {
                "recipient": {"id": sender_id},
                "message": {"text": message}
            }
            params = {"access_token": self.page_access_token}
            
            response = requests.post(url, json=payload, params=params)
            return response.status_code == 200
        except Exception as e:
            print(f"Error enviando mensaje Messenger: {str(e)}")
            return False

# Instancia del adaptador
messenger_adapter = MessengerAdapter()

@router.get("/messenger/webhook")
async def messenger_verify(hub_mode: str = None, hub_verify_token: str = None, hub_challenge: str = None):
    """
    Verificación del webhook de Messenger.
    """
    if hub_mode == "subscribe" and hub_verify_token == messenger_adapter.verify_token:
        return int(hub_challenge)
    else:
        raise HTTPException(status_code=403, detail="Forbidden")

@router.post("/messenger/webhook")
async def messenger_webhook(payload: dict):
    """
    Webhook para recibir mensajes de Messenger.
    Convierte el payload a UnifiedMessage y lo envía al core.
    """
    try:
        # API key hardcodeada para demo
        api_key = "test_api_key"
        
        # Convertir a mensaje unificado
        unified_message = messenger_adapter.convert_to_unified(payload, api_key)
        
        # Enviar al core para procesamiento
        response = requests.post(
            messenger_adapter.api_url,
            json=unified_message.dict(),
            params={"api_key": api_key}
        )
        
        if response.status_code == 200:
            result = response.json()
            
            # Si hay respuesta, enviarla por Messenger
            if result.get("success") and result.get("response"):
                unified_response = UnifiedResponse(**result["response"])
                messenger_adapter.send_message(
                    unified_message.sender_id, 
                    unified_response.reply_text
                )
            
            return {"status": "processed", "channel": "messenger"}
        else:
            raise HTTPException(status_code=500, detail="Error processing message")
            
    except ValueError as e:
        return {"status": "ignored", "reason": str(e)}
    except Exception as e:
        print(f"Error en webhook Messenger: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))