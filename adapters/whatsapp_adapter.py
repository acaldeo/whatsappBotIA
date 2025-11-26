# adapters/whatsapp_adapter.py - Adaptador para WhatsApp
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
from typing import Dict, Any
from sqlalchemy.orm import Session

from models.unified_models import UnifiedMessage, UnifiedResponse
from app.database import get_db

router = APIRouter()

class WhatsAppAdapter:
    """
    Adaptador para WhatsApp que convierte mensajes específicos del canal
    al formato unificado y viceversa.
    """
    
    def __init__(self):
        self.channel = "whatsapp"
        self.api_url = "http://localhost:8000/events/message"  # URL del core
    
    def convert_to_unified(self, webhook_payload: Dict[str, Any], api_key: str) -> UnifiedMessage:
        """
        Convierte payload de WhatsApp a UnifiedMessage.
        Soporta múltiples formatos de webhook.
        """
        # Formato UltraMsg con data
        if "data" in webhook_payload and "event_type" in webhook_payload:
            data = webhook_payload["data"]
            # Ignorar mensajes salientes
            if data.get("fromMe", False):
                raise ValueError("Ignoring outgoing message")
            
            sender_id = data.get("from", "").split("@")[0] if "@" in data.get("from", "") else data.get("from", "")
            message = data.get("body", "")
        
        # Formato UltraMsg simple
        elif "body" in webhook_payload and "from" in webhook_payload:
            sender_id = webhook_payload.get("from", "").split("@")[0] if "@" in webhook_payload.get("from", "") else webhook_payload.get("from", "")
            message = webhook_payload.get("body", "")
        
        # Formato personalizado
        else:
            sender_id = webhook_payload.get("from", "")
            message = webhook_payload.get("message", "")
        
        if not sender_id or not message:
            raise ValueError("Invalid WhatsApp payload: missing sender or message")
        
        return UnifiedMessage(
            sender_id=sender_id,
            channel=self.channel,
            message=message,
            raw_payload=webhook_payload
        )
    
    def convert_from_unified(self, response: UnifiedResponse, sender_id: str) -> Dict[str, Any]:
        """
        Convierte UnifiedResponse a formato específico de WhatsApp.
        """
        return {
            "to": sender_id,
            "message": response.reply_text,
            "actions": response.actions,
            "metadata": response.metadata
        }
    
    def send_message(self, sender_id: str, message: str) -> bool:
        """
        Envía mensaje por WhatsApp usando el servicio existente.
        """
        try:
            from app.utils.whatsapp_service import send_whatsapp_message
            send_whatsapp_message(sender_id, message)
            return True
        except Exception as e:
            print(f"Error enviando mensaje WhatsApp: {str(e)}")
            return False

# Instancia del adaptador
whatsapp_adapter = WhatsAppAdapter()

@router.post("/whatsapp/webhook")
async def whatsapp_webhook(payload: dict, db: Session = Depends(get_db)):
    """
    Webhook para recibir mensajes de WhatsApp.
    Convierte el payload a UnifiedMessage y procesa directamente.
    """
    try:
        from core.message_router import MessageRouter
        
        api_key = payload.get("api_key", "test_api_key")
        unified_message = whatsapp_adapter.convert_to_unified(payload, api_key)
        
        # Procesar directamente sin HTTP
        router = MessageRouter()
        result = router.handle_unified_message(unified_message, db, api_key)
        
        # Enviar respuesta si es exitosa
        if result.success:
            whatsapp_adapter.send_message(
                unified_message.sender_id, 
                result.response.reply_text
            )
        
        return {"status": "processed", "channel": "whatsapp"}
        
    except ValueError as e:
        return {"status": "ignored", "reason": str(e)}
    except Exception as e:
        print(f"Error en webhook WhatsApp: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))