# adapters/sms_adapter.py - Adaptador para SMS
from fastapi import APIRouter, HTTPException
from datetime import datetime
import requests
from typing import Dict, Any

from models.unified_models import UnifiedMessage, UnifiedResponse

router = APIRouter()

class SMSAdapter:
    """
    Adaptador para SMS que convierte mensajes específicos del canal
    al formato unificado y viceversa.
    """
    
    def __init__(self):
        self.channel = "sms"
        self.api_url = "http://localhost:8000/events/message"
        self.twilio_account_sid = "YOUR_TWILIO_ACCOUNT_SID"  # Configurar en producción
        self.twilio_auth_token = "YOUR_TWILIO_AUTH_TOKEN"
        self.twilio_phone_number = "YOUR_TWILIO_PHONE_NUMBER"
    
    def convert_to_unified(self, webhook_payload: Dict[str, Any], api_key: str) -> UnifiedMessage:
        """
        Convierte payload de SMS (Twilio) a UnifiedMessage.
        Formato esperado: {"From": "+1234567890", "Body": "hola", "MessageSid": "..."}
        """
        sender_id = webhook_payload.get("From", "").replace("+", "")
        message_text = webhook_payload.get("Body", "")
        
        if not sender_id or not message_text:
            raise ValueError("Invalid SMS payload: missing From or Body")
        
        return UnifiedMessage(
            sender_id=sender_id,
            channel=self.channel,
            message=message_text,
            timestamp=datetime.utcnow(),
            raw_payload=webhook_payload
        )
    
    def convert_from_unified(self, response: UnifiedResponse, sender_id: str) -> Dict[str, Any]:
        """
        Convierte UnifiedResponse a formato específico de SMS.
        """
        return {
            "to": f"+{sender_id}",
            "from": self.twilio_phone_number,
            "body": response.reply_text
        }
    
    def send_message(self, sender_id: str, message: str) -> bool:
        """
        Envía mensaje por SMS usando Twilio.
        """
        try:
            from twilio.rest import Client
            
            client = Client(self.twilio_account_sid, self.twilio_auth_token)
            
            message = client.messages.create(
                body=message,
                from_=self.twilio_phone_number,
                to=f"+{sender_id}"
            )
            
            return message.sid is not None
        except Exception as e:
            print(f"Error enviando SMS: {str(e)}")
            return False

# Instancia del adaptador
sms_adapter = SMSAdapter()

@router.post("/sms/webhook")
async def sms_webhook(payload: dict):
    """
    Webhook para recibir mensajes SMS (Twilio).
    Convierte el payload a UnifiedMessage y lo envía al core.
    """
    try:
        # API key hardcodeada para demo
        api_key = "test_api_key"
        
        # Convertir a mensaje unificado
        unified_message = sms_adapter.convert_to_unified(payload, api_key)
        
        # Enviar al core para procesamiento
        response = requests.post(
            sms_adapter.api_url,
            json=unified_message.dict(),
            params={"api_key": api_key}
        )
        
        if response.status_code == 200:
            result = response.json()
            
            # Si hay respuesta, enviarla por SMS
            if result.get("success") and result.get("response"):
                unified_response = UnifiedResponse(**result["response"])
                sms_adapter.send_message(
                    unified_message.sender_id, 
                    unified_response.reply_text
                )
            
            return {"status": "processed", "channel": "sms"}
        else:
            raise HTTPException(status_code=500, detail="Error processing message")
            
    except ValueError as e:
        return {"status": "ignored", "reason": str(e)}
    except Exception as e:
        print(f"Error en webhook SMS: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))