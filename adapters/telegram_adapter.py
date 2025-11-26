# adapters/telegram_adapter.py - Adaptador para Telegram
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime
import requests
from typing import Dict, Any
from sqlalchemy.orm import Session

from models.unified_models import UnifiedMessage, UnifiedResponse
from app.database import get_db

router = APIRouter()

class TelegramAdapter:
    """
    Adaptador para Telegram que convierte mensajes específicos del canal
    al formato unificado y viceversa.
    """
    
    def __init__(self):
        self.channel = "telegram"
        self.api_url = "http://localhost:8000/events/message"
        self.bot_token = "7707053306:AAF0IuNlYzAccQigX-o2OUxjw9GgvNAMuWQ"  # Configurar en producción
    
    def convert_to_unified(self, webhook_payload: Dict[str, Any], api_key: str) -> UnifiedMessage:
        """
        Convierte payload de Telegram a UnifiedMessage.
        Formato esperado: {"message": {"from": {"id": 123}, "text": "hola"}}
        """
        message_data = webhook_payload.get("message", {})
        
        sender_id = str(message_data.get("from", {}).get("id", ""))
        message_text = message_data.get("text", "")
        
        if not sender_id or not message_text:
            raise ValueError("Invalid Telegram payload: missing sender or message")
        
        return UnifiedMessage(
            sender_id=sender_id,
            channel=self.channel,
            message=message_text,
            raw_payload=webhook_payload
        )
    
    def convert_from_unified(self, response: UnifiedResponse, sender_id: str) -> Dict[str, Any]:
        """
        Convierte UnifiedResponse a formato específico de Telegram.
        """
        return {
            "chat_id": sender_id,
            "text": response.reply_text,
            "parse_mode": "Markdown"
        }
    
    def send_message(self, sender_id: str, message: str) -> bool:
        """
        Envía mensaje por Telegram usando Bot API.
        """
        try:
            url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"
            payload = {
                "chat_id": sender_id,
                "text": message,
                "parse_mode": "Markdown"
            }
            response = requests.post(url, json=payload)
            return response.status_code == 200
        except Exception as e:
            print(f"Error enviando mensaje Telegram: {str(e)}")
            return False

# Instancia del adaptador
telegram_adapter = TelegramAdapter()

@router.post("/telegram/webhook")
async def telegram_webhook(payload: dict, db: Session = Depends(get_db)):
    """
    Webhook para recibir mensajes de Telegram.
    """
    try:
        from core.message_router import MessageRouter
        
        api_key = "test_api_key"
        unified_message = telegram_adapter.convert_to_unified(payload, api_key)
        
        router = MessageRouter()
        result = router.handle_unified_message(unified_message, db, api_key)
        
        if result.success:
            telegram_adapter.send_message(
                unified_message.sender_id, 
                result.response.reply_text
            )
        
        return {"status": "processed", "channel": "telegram"}
        
    except ValueError as e:
        return {"status": "ignored", "reason": str(e)}
    except Exception as e:
        print(f"Error en webhook Telegram: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))