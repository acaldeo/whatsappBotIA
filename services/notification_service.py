# services/notification_service.py - Servicio de notificaciones multicanal
from sqlalchemy.orm import Session
from app import crud
from typing import Optional

class NotificationService:
    """
    Servicio para enviar notificaciones a comerciantes y clientes.
    Desacoplado de canales específicos.
    """
    
    def notify_merchant_new_order(self, db: Session, order_id: int, channel: str):
        """
        Notifica al comerciante sobre un nuevo pedido.
        """
        order = crud.get_order(db, order_id)
        if not order:
            return
        
        company = crud.get_company(db, order.company_id)
        customer = crud.get_customer(db, order.customer_id)
        
        if not company.whatsapp_number:
            return
        
        # Formatear mensaje de notificación
        message = self._format_merchant_notification(order, customer, company, channel)
        
        # Por ahora solo enviamos por WhatsApp, pero esto se puede extender
        if company.whatsapp_number:
            self._send_whatsapp_notification(company.whatsapp_number, message)
    
    def _format_merchant_notification(self, order, customer, company, channel: str) -> str:
        """
        Formatea el mensaje de notificación para el comerciante.
        """
        channel_emoji = {
            "whatsapp": "📱",
            "telegram": "✈️", 
            "webchat": "💻",
            "messenger": "💬",
            "sms": "📟",
            "email": "📧"
        }.get(channel, "📨")
        
        message = f"🆕 Nuevo pedido desde {channel_emoji} {channel.upper()}!\n\n"
        message += f"📦 Pedido #{order.id}\n"
        message += f"👤 Cliente: {customer.name}\n"
        message += f"📱 Teléfono: {customer.phone_number}\n"
        message += f"💰 Total: ${order.total:.2f}\n"
        message += f"📅 Fecha: {order.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"
        
        if order.deposit_required > 0:
            message += f"💳 Seña requerida: ${order.deposit_required:.2f} ({order.deposit_percentage}%)\n"
            if company.deposit_alias:
                message += f"📍 Alias: {company.deposit_alias}\n"
        
        return message
    
    def _send_whatsapp_notification(self, phone: str, message: str):
        """
        Envía notificación por WhatsApp (usando el servicio existente).
        """
        try:
            from app.utils.whatsapp_service import send_whatsapp_message
            send_whatsapp_message(phone, message)
            print(f"Notificación enviada al comerciante {phone}")
        except Exception as e:
            print(f"Error enviando notificación WhatsApp: {str(e)}")
    
    def notify_customer_order_status(self, db: Session, order_id: int, status: str, channel: str):
        """
        Notifica al cliente sobre cambios en el estado del pedido.
        """
        # Implementar según necesidades
        pass