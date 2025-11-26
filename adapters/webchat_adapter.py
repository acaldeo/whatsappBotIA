# adapters/webchat_adapter.py - Adaptador para WebChat
from fastapi import APIRouter, HTTPException, WebSocket, WebSocketDisconnect, Depends
from datetime import datetime
import json
from typing import Dict, Any, List
from sqlalchemy.orm import Session

from models.unified_models import UnifiedMessage, UnifiedResponse
from app.database import get_db

router = APIRouter()

class WebChatAdapter:
    """
    Adaptador para WebChat que maneja conexiones WebSocket
    y convierte mensajes al formato unificado.
    """
    
    def __init__(self):
        self.channel = "webchat"
        self.api_url = "http://localhost:8000/events/message"
        self.active_connections: List[WebSocket] = []
    
    def convert_to_unified(self, message_data: Dict[str, Any], api_key: str) -> UnifiedMessage:
        """
        Convierte mensaje de WebChat a UnifiedMessage.
        Formato esperado: {"sender_id": "user123", "message": "hola", "session_id": "abc"}
        """
        sender_id = message_data.get("sender_id", "")
        message_text = message_data.get("message", "")
        
        if not sender_id or not message_text:
            raise ValueError("Invalid WebChat payload: missing sender_id or message")
        
        return UnifiedMessage(
            sender_id=sender_id,
            channel=self.channel,
            message=message_text,
            raw_payload=message_data
        )
    
    def convert_from_unified(self, response: UnifiedResponse, sender_id: str) -> Dict[str, Any]:
        """
        Convierte UnifiedResponse a formato específico de WebChat.
        """
        return {
            "type": "message",
            "sender": "bot",
            "message": response.reply_text,
            "timestamp": datetime.utcnow().isoformat(),
            "actions": response.actions,
            "metadata": response.metadata
        }
    
    async def connect(self, websocket: WebSocket):
        """Acepta nueva conexión WebSocket"""
        await websocket.accept()
        self.active_connections.append(websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Remueve conexión WebSocket"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
    
    async def send_message(self, websocket: WebSocket, message: dict):
        """Envía mensaje por WebSocket"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            print(f"Error enviando mensaje WebSocket: {str(e)}")

# Instancia del adaptador
webchat_adapter = WebChatAdapter()

@router.websocket("/webchat/ws")
async def webchat_websocket(websocket: WebSocket):
    """
    WebSocket endpoint para WebChat.
    Maneja conexiones en tiempo real.
    """
    await webchat_adapter.connect(websocket)
    try:
        while True:
            # Recibir mensaje del cliente
            data = await websocket.receive_text()
            message_data = json.loads(data)
            
            # API key hardcodeada para demo
            api_key = "test_api_key"
            
            # Convertir a mensaje unificado
            unified_message = webchat_adapter.convert_to_unified(message_data, api_key)
            
            # Enviar al core para procesamiento
            message_data = unified_message.model_dump()
            message_data['timestamp'] = message_data['timestamp'].isoformat()
            response = requests.post(
                webchat_adapter.api_url,
                json=message_data,
                params={"api_key": api_key}
            )
            
            if response.status_code == 200:
                result = response.json()
                
                # Si hay respuesta, enviarla por WebSocket
                if result.get("success") and result.get("response"):
                    unified_response = UnifiedResponse(**result["response"])
                    response_message = webchat_adapter.convert_from_unified(
                        unified_response, 
                        unified_message.sender_id
                    )
                    await webchat_adapter.send_message(websocket, response_message)
            
    except WebSocketDisconnect:
        webchat_adapter.disconnect(websocket)
    except Exception as e:
        print(f"Error en WebSocket: {str(e)}")
        webchat_adapter.disconnect(websocket)

@router.post("/webchat/message")
async def webchat_http_message(payload: dict, db: Session = Depends(get_db)):
    """
    Endpoint HTTP para WebChat.
    """
    try:
        from core.message_router import MessageRouter
        
        api_key = "test_api_key"
        unified_message = webchat_adapter.convert_to_unified(payload, api_key)
        
        router = MessageRouter()
        result = router.handle_unified_message(unified_message, db, api_key)
        
        if result.success:
            return webchat_adapter.convert_from_unified(
                result.response, 
                unified_message.sender_id
            )
        
        return {"status": "processed", "channel": "webchat"}
        
    except Exception as e:
        print(f"Error en WebChat HTTP: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))