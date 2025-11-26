# models/unified_models.py - Modelos unificados para arquitectura multicanal
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, List, Any

class UnifiedMessage(BaseModel):
    """
    Modelo unificado para mensajes entrantes de cualquier canal.
    Todos los adaptadores deben convertir sus mensajes a este formato.
    """
    sender_id: str  # ID único del remitente en el canal
    channel: str    # Canal origen: whatsapp, telegram, webchat, messenger, sms, email
    message: str    # Contenido del mensaje
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    raw_payload: Dict[str, Any]  # Payload original del canal para debugging

class UnifiedResponse(BaseModel):
    """
    Modelo unificado para respuestas salientes a cualquier canal.
    El core siempre responde en este formato, los adaptadores lo convierten.
    """
    reply_text: str
    actions: Optional[List[Dict[str, Any]]] = None  # Acciones adicionales (botones, etc.)
    metadata: Optional[Dict[str, Any]] = None       # Metadatos específicos del canal

class MessageProcessingResult(BaseModel):
    """
    Resultado del procesamiento de un mensaje unificado.
    """
    success: bool
    response: UnifiedResponse
    order_id: Optional[int] = None
    customer_id: Optional[int] = None
    error_message: Optional[str] = None