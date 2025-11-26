# routers/events.py - Endpoints internos para eventos unificados
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from models.unified_models import UnifiedMessage, MessageProcessingResult
from core.message_router import MessageRouter
from services.notification_service import NotificationService

router = APIRouter()
message_router = MessageRouter()
notification_service = NotificationService()

@router.post("/events/message", response_model=MessageProcessingResult)
def process_unified_message(
    message: UnifiedMessage, 
    api_key: str,
    db: Session = Depends(get_db)
):
    """
    Endpoint interno para procesar mensajes unificados.
    Todos los adaptadores envían mensajes aquí después de convertirlos a UnifiedMessage.
    """
    # Procesar mensaje
    result = message_router.handle_unified_message(message, db, api_key)
    
    # Enviar notificaciones si es necesario
    if result.success and result.order_id:
        try:
            notification_service.notify_merchant_new_order(
                db, result.order_id, message.channel
            )
        except Exception as e:
            print(f"Error enviando notificación: {str(e)}")
    
    return result

@router.post("/events/order")
def process_order_event(order_data: dict, db: Session = Depends(get_db)):
    """
    Endpoint para eventos específicos de pedidos (confirmaciones, cancelaciones, etc.)
    """
    # Lógica para procesar eventos de pedidos
    return {"message": "Order event processed"}

@router.get("/health")
def health_check():
    """
    Endpoint de salud para verificar que la API esté funcionando
    """
    return {"status": "healthy", "service": "multichannel-api"}