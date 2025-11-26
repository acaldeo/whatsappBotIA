# core/message_router.py - Router central para procesar mensajes unificados
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Dict, Any
import re

from models.unified_models import UnifiedMessage, UnifiedResponse, MessageProcessingResult
from app import crud, schemas, models
from app.database import get_db

class MessageRouter:
    """
    Router central que procesa mensajes unificados sin conocer el canal específico.
    Maneja la lógica de negocio: comandos, pedidos, consultas de estado.
    """
    
    def __init__(self):
        self.predefined_responses = {
            "hola": "👋 ¡Hola! Soy tu asistente virtual. Escribí 'menu' para ver los productos.",
            "menu": "📋 Nuestro menú disponible hoy incluye pizza, burger y empanadas.",
            "gracias": "🙏 ¡Gracias por tu mensaje! Estamos para ayudarte."
        }
    
    def handle_unified_message(self, message: UnifiedMessage, db: Session, api_key: str) -> MessageProcessingResult:
        """
        Procesa un mensaje unificado y retorna una respuesta unificada.
        """
        try:
            # Identificar empresa por API key
            company = crud.get_company_by_api_key(db, api_key)
            if not company:
                return MessageProcessingResult(
                    success=False,
                    response=UnifiedResponse(reply_text="Empresa no encontrada"),
                    error_message="Company not found"
                )
            
            # Buscar o crear cliente
            customer = crud.get_customer_by_phone(db, company_id=company.id, phone_number=message.sender_id)
            if not customer:
                customer = crud.create_customer(
                    db, 
                    schemas.CustomerCreate(phone_number=message.sender_id, name=message.sender_id), 
                    company_id=company.id
                )
            
            # Actualizar último mensaje
            crud.update_customer(
                db=db,
                customer_id=customer.id,
                company_id=company.id,
                customer_update=schemas.CustomerUpdate(last_message=message.message)
            )
            
            # Guardar mensaje en historial
            crud.create_chat_message(
                db, 
                schemas.ChatMessageCreate(
                    company_id=company.id, 
                    customer_id=customer.id, 
                    sender="customer", 
                    message=message.message
                )
            )
            
            # Procesar mensaje
            text_lower = message.message.lower()
            
            # 1. Verificar consulta de estado
            if "estado" in text_lower or "pedido" in text_lower:
                return self._handle_order_status(message, db, company, customer)
            
            # 2. Verificar respuestas predefinidas
            for key, response in self.predefined_responses.items():
                if key in text_lower:
                    return MessageProcessingResult(
                        success=True,
                        response=UnifiedResponse(reply_text=response),
                        customer_id=customer.id
                    )
            
            # 3. Procesar como pedido
            return self._handle_order_creation(message, db, company, customer)
            
        except Exception as e:
            return MessageProcessingResult(
                success=False,
                response=UnifiedResponse(reply_text="Error procesando mensaje"),
                error_message=str(e)
            )
    
    def _handle_order_status(self, message: UnifiedMessage, db: Session, company, customer) -> MessageProcessingResult:
        """Maneja consultas de estado de pedidos"""
        text_lower = message.message.lower()
        match = re.search(r'(?:estado|pedido)\s*(\d+)', text_lower)
        
        if match:
            order_id = int(match.group(1))
            order = crud.get_order_by_id_and_company(db, order_id, company.id)
        else:
            order = crud.get_latest_order_for_customer(db, customer.id, company.id)
        
        if order:
            response_text = f"🧾 Pedido #{order.id} - Estado: {order.status} - Total: ${order.total}"
            if order.deposit_required > 0:
                response_text += f" - Seña: ${order.deposit_required:.2f} ({order.deposit_percentage}%)"
        else:
            response_text = "No encontramos pedidos recientes a tu nombre."
        
        return MessageProcessingResult(
            success=True,
            response=UnifiedResponse(reply_text=response_text),
            customer_id=customer.id
        )
    
    def _handle_order_creation(self, message: UnifiedMessage, db: Session, company, customer) -> MessageProcessingResult:
        """Maneja creación de pedidos"""
        products = self._parse_message(message.message)
        
        if not products:
            return MessageProcessingResult(
                success=True,
                response=UnifiedResponse(reply_text="Por favor especifica productos y cantidades, ej: '2 pizza 1 burger'."),
                customer_id=customer.id
            )
        
        total = 0
        order_items = []
        
        for product_name, quantity in products.items():
            product = db.query(models.Product).filter(
                models.Product.company_id == company.id,
                models.Product.name.ilike(f"%{product_name}%")
            ).first()
            
            if product:
                price = product.price * quantity
                total += price
                order_items.append(schemas.OrderItemCreate(
                    order_id=0, 
                    product_id=product.id, 
                    quantity=quantity, 
                    price=price
                ))
        
        if not order_items:
            return MessageProcessingResult(
                success=True,
                response=UnifiedResponse(reply_text="No se encontraron productos válidos en tu mensaje."),
                customer_id=customer.id
            )
        
        # Calcular seña
        deposit_amount = 0.0
        if company.require_deposit and company.deposit_percentage > 0:
            deposit_amount = total * (company.deposit_percentage / 100)
        
        # Crear pedido
        items = [schemas.OrderItemCreateInOrder(
            product_id=item.product_id,
            quantity=item.quantity,
            unit_price=item.price
        ) for item in order_items]
        
        order = crud.create_order(db, schemas.OrderCreate(
            company_id=company.id,
            customer_id=customer.id,
            items=items,
            total=total,
            deposit_required=deposit_amount,
            deposit_percentage=company.deposit_percentage if company.require_deposit else 0.0,
            deposit_paid=False,
            raw_message=message.message,
            structured=str(products)
        ), company.id)
        
        # Generar respuesta
        if company.require_deposit and deposit_amount > 0:
            if company.deposit_alias:
                response_text = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\nPara confirmar, por favor enviá una seña de ${deposit_amount:.2f} a {company.deposit_alias}.\n¡Gracias por tu compra!"
            else:
                response_text = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\nPara confirmar, por favor enviá una seña de ${deposit_amount:.2f}.\n¡Gracias por tu compra!"
        else:
            response_text = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\n¡Gracias por tu compra!"
        
        return MessageProcessingResult(
            success=True,
            response=UnifiedResponse(
                reply_text=response_text,
                metadata={
                    "order_id": order.id,
                    "total": total,
                    "deposit_required": deposit_amount
                }
            ),
            order_id=order.id,
            customer_id=customer.id
        )
    
    def _parse_message(self, text: str) -> Dict[str, int]:
        """Parsea mensaje para extraer productos y cantidades"""
        products = {}
        tokens = text.lower().split()
        i = 0
        while i < len(tokens):
            if tokens[i].isdigit():
                quantity = int(tokens[i])
                product_name = []
                i += 1
                while i < len(tokens) and not tokens[i].isdigit():
                    product_name.append(tokens[i])
                    i += 1
                if product_name:
                    full_name = ' '.join(product_name)
                    products[full_name] = quantity
            else:
                i += 1
        return products