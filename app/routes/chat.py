# routes/chat.py - Endpoint para el webhook de WhatsApp
# Este archivo maneja la recepción de mensajes de WhatsApp, procesa pedidos
# y responde automáticamente al cliente

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from ..database import get_db
from .. import crud, schemas, models
from ..utils.whatsapp_client import WhatsAppClient
from ..utils.whatsapp_service import send_whatsapp_message
import re

# Diccionario de respuestas automáticas predefinidas
RESPUESTAS_PREDEFINIDAS = {
    "hola": "👋 ¡Hola! Soy tu asistente virtual. Escribí 'menu' para ver los productos.",
    "menu": "📋 Nuestro menú disponible hoy incluye pizza, burger y empanadas.",
    "gracias": "🙏 ¡Gracias por tu mensaje! Estamos para ayudarte."
}

# Crear el router para los endpoints de chat
router = APIRouter()

# Inicializar el cliente de WhatsApp (placeholder para integración real)
whatsapp_client = WhatsAppClient(api_key="your_whatsapp_api_key")

def parse_message(text: str):
    """
    Función para parsear el mensaje del cliente y extraer productos y cantidades.

    Usa un algoritmo simple para encontrar patrones como "2 pizza napolitana", "1 gaseosa".
    Ejemplo: "2 pizza napolitana 1 gaseosa" -> {"pizza napolitana": 2, "gaseosa": 1}

    Args:
        text (str): Texto del mensaje del cliente

    Returns:
        dict: Diccionario con productos y cantidades
    """
    products = {}
    # Split the text into tokens and parse sequentially
    tokens = text.lower().split()
    i = 0
    while i < len(tokens):
        if tokens[i].isdigit():
            quantity = int(tokens[i])
            # Collect product name until next number or end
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

@router.post("/webhook")
def receive_message(message: dict, db: Session = Depends(get_db)):
    """
    Endpoint principal para recibir mensajes de WhatsApp y procesar pedidos.

    Soporta dos formatos:
    1. Formato personalizado: {"api_key": "...", "from": "...", "message": "..."}
    2. Formato UltraMsg: {"from": "...", "body": "..."} (api_key hardcodeada)

    Proceso:
    1. Validar y extraer datos
    2. Buscar o crear cliente
    3. Parsear mensaje para productos
    4. Crear pedido y items
    5. Responder al cliente
    6. Guardar historial de chat

    Retorna JSON con el resultado del procesamiento.
    """
    print(f"Received webhook payload: {message}")
    # Verificar formato UltraMsg o personalizado
    if "data" in message and "event_type" in message:
        # Formato UltraMsg con data
        data = message["data"]
        api_key = "test_api_key"  # Hardcodeado para la instancia
        phone_number = data.get("from").split("@")[0] if "@" in data.get("from", "") else data.get("from")
        text = data.get("body")
        # Solo procesar mensajes entrantes (no fromMe)
        if data.get("fromMe", False):
            return {"message": "Ignored outgoing message"}
    elif "body" in message and "from" in message:
        # Formato UltraMsg simple
        api_key = "test_api_key"  # Hardcodeado para la instancia
        phone_number = message.get("from").split("@")[0] if "@" in message.get("from", "") else message.get("from")
        text = message.get("body")
    else:
        # Formato personalizado
        api_key = message.get("api_key")
        phone_number = message.get("from")
        text = message.get("message")

    # Validar que todos los campos requeridos estén presentes
    if not api_key or not phone_number or not text:
        raise HTTPException(status_code=400, detail="Invalid message: missing api_key, from, or message/body")

    # Identificar la empresa usando la API key
    company = crud.get_company_by_api_key(db, api_key)
    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    # Validar configuración de seña
    if company.require_deposit and not company.deposit_alias:
        raise HTTPException(status_code=400, detail="La empresa requiere seña pero no tiene configurado el alias de depósito")

    # Buscar cliente existente o crear uno nuevo
    customer = crud.get_customer_by_phone(db, company_id=company.id, phone_number=phone_number)
    if not customer:
        # Si no existe, crear cliente con nombre igual al número de teléfono
        customer = crud.create_customer(db, schemas.CustomerCreate(phone_number=phone_number, name=phone_number), company_id=company.id)

    # Actualizar el último mensaje del cliente
    crud.update_customer(
        db=db,
        customer_id=customer.id,
        company_id=company.id,
        customer_update=schemas.CustomerUpdate(last_message=text)
    )

    # Guardar el mensaje entrante en el historial de chat
    crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="customer", message=text))

    # Verificar si el mensaje es una consulta de estado de pedido
    text_lower = text.lower()
    if "estado" in text_lower or "pedido" in text_lower:
        # Buscar número de pedido en el mensaje (e.g., "estado 5" or "pedido 5")
        match = re.search(r'(?:estado|pedido)\s*(\d+)', text_lower)
        if match:
            # Si se especifica un número de pedido, buscar ese pedido
            order_id = int(match.group(1))
            order = crud.get_order_by_id_and_company(db, order_id, company.id)
        else:
            # Si no se especifica, buscar el último pedido del cliente
            order = crud.get_latest_order_for_customer(db, customer.id, company.id)

        if order:
            # Formatear respuesta con detalles del pedido
            response_message = f"🧾 Pedido #{order.id} - Estado: {order.status} - Total: ${order.total}"
            if order.deposit_required > 0:
                response_message += f" - Seña: ${order.deposit_required:.2f} ({order.deposit_percentage}%)"
        else:
            # Si no hay pedidos
            response_message = "No encontramos pedidos recientes a tu nombre."

        # Enviar respuesta por WhatsApp
        try:
            send_whatsapp_message(phone_number, response_message)
            # Guardar la respuesta del bot en el historial
            crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="bot", message=response_message))
        except Exception as e:
            print(f"Error enviando respuesta de estado: {str(e)}")
        # Retornar respuesta
        return {"message": response_message}

    # Verificar si el mensaje coincide con respuestas predefinidas
    text_lower = text.lower()
    matched_response = None
    for key in RESPUESTAS_PREDEFINIDAS:
        if key in text_lower:
            matched_response = RESPUESTAS_PREDEFINIDAS[key]
            break

    if matched_response:
        # Enviar respuesta automática
        print(f"Respuesta automática enviada para '{text}'")
        try:
            send_whatsapp_message(phone_number, matched_response)
            # Guardar la respuesta del bot en el historial
            crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="bot", message=matched_response))
        except Exception as e:
            print(f"Error enviando respuesta automática: {str(e)}")
        # Retornar respuesta predefinida
        return {"reply": matched_response}

    # Parsear el mensaje para identificar productos y cantidades
    products = parse_message(text)

    if products:
        # Si se encontraron productos, procesar el pedido
        print(f"Procesando pedido para '{text}'")
        total = 0
        order_items = []
        for product_name, quantity in products.items():
            # Buscar el producto por nombre en la empresa (case-insensitive, substring match)
            product = db.query(models.Product).filter(
                models.Product.company_id == company.id,
                models.Product.name.ilike(f"%{product_name}%")
            ).first()
            if product:
                # Calcular precio y agregar al total
                price = product.price * quantity
                total += price
                order_items.append(schemas.OrderItemCreate(order_id=0, product_id=product.id, quantity=quantity, price=price))

        if order_items:
            # Calcular monto de seña si la empresa lo requiere
            if company.require_deposit and company.deposit_percentage > 0:
                deposit_amount = total * (company.deposit_percentage / 100)
            else:
                deposit_amount = 0.0

            # Convertir order_items a OrderItemCreateInOrder
            items = [schemas.OrderItemCreateInOrder(
                product_id=item.product_id,
                quantity=item.quantity,
                unit_price=item.price
            ) for item in order_items]

            # Si hay items válidos, crear el pedido
            order = crud.create_order(db, schemas.OrderCreate(
                company_id=company.id,
                customer_id=customer.id,
                items=items,
                total=total,
                deposit_required=deposit_amount,
                deposit_percentage=company.deposit_percentage if company.require_deposit else 0.0,
                deposit_paid=False,
                raw_message=text,
                structured=str(products)
            ), company.id)

            # Generar mensaje de confirmación según la configuración de la empresa
            if company.require_deposit and deposit_amount > 0:
                if company.deposit_alias:
                    confirmation_message = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\nPara confirmar, por favor enviá una seña de ${deposit_amount:.2f} a {company.deposit_alias}.\n¡Gracias por tu compra!"
                else:
                    confirmation_message = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\nPara confirmar, por favor enviá una seña de ${deposit_amount:.2f}.\n¡Gracias por tu compra!"
            else:
                confirmation_message = f"Hola 👋, tu pedido fue registrado correctamente en *{company.name}*.\nTotal del pedido: ${total:.2f}.\n¡Gracias por tu compra!"

            # Enviar mensaje con manejo de errores
            try:
                send_whatsapp_message(phone_number, confirmation_message)
                # Guardar la respuesta del bot en el historial
                crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="bot", message=confirmation_message))
            except Exception as e:
                print(f"Error enviando confirmación de pedido: {str(e)}")
                # Continuar sin fallar el flujo principal

            # Enviar notificación al comerciante si tiene número de WhatsApp configurado
            # Esta funcionalidad notifica automáticamente al comerciante sobre nuevos pedidos
            # Incluye todos los detalles relevantes del pedido para que pueda procesarlo
            if company.whatsapp_number:
                try:
                    # Formatear mensaje de notificación para el comerciante con todos los detalles
                    merchant_message = "🆕 Nuevo pedido registrado!\n\n"
                    merchant_message += f"📦 Pedido #{order.id}\n"
                    merchant_message += f"👤 Cliente: {customer.name}\n"
                    merchant_message += f"📱 Teléfono: {customer.phone_number}\n"
                    merchant_message += f"💰 Total: ${total:.2f}\n"
                    merchant_message += f"📅 Fecha: {order.created_at.strftime('%Y-%m-%d %H:%M')}\n\n"
                    merchant_message += "🛒 Productos:\n"
                    for item in order_items:
                        product = crud.get_product(db, item.product_id)
                        merchant_message += f"• {item.quantity}x {product.name} - ${item.price:.2f}\n"
                    if company.require_deposit and deposit_amount > 0:
                        merchant_message += f"\n💳 Seña requerida: ${deposit_amount:.2f} ({company.deposit_percentage}%)"
                        if company.deposit_alias:
                            merchant_message += f" a {company.deposit_alias}"

                    # Enviar notificación al comerciante usando el servicio de WhatsApp
                    send_whatsapp_message(company.whatsapp_number, merchant_message)
                    print(f"Notificación enviada al comerciante {company.whatsapp_number}")
                except Exception as e:
                    print(f"Error enviando notificación al comerciante: {str(e)}")
                    # Continuar sin fallar el flujo principal para no interrumpir la experiencia del cliente

            # Retornar respuesta exitosa con mensaje personalizado o por defecto
            if company.response_message:
                response_msg = company.response_message
            else:
                response_msg = "Pedido registrado"
            
            # Si requiere seña, incluir información en el mensaje
            if company.require_deposit and deposit_amount > 0:
                response_msg += f". Se requiere una seña de ${deposit_amount:.2f} ({company.deposit_percentage}%)."
            
            return {
                "message": response_msg,
                "order_id": order.id,
                "customer_id": customer.id,
                "deposit_required": deposit_amount,
                "deposit_percentage": company.deposit_percentage,
                "deposit_paid": False
            }
        else:
            # Si no hay productos válidos
            print(f"No valid products found in '{text}'")
            error_message = "No valid products found in your message."
            try:
                send_whatsapp_message(phone_number, error_message)
                crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="bot", message=error_message))
            except Exception as e:
                print(f"Error enviando mensaje de error: {str(e)}")
            return {"message": "No valid products found"}
    else:
        # Si no se parsearon productos
        print(f"No products parsed in '{text}'")
        help_message = "Please specify products and quantities, e.g., '2 pizza 1 burger'."
        try:
            send_whatsapp_message(phone_number, help_message)
            crud.create_chat_message(db, schemas.ChatMessageCreate(company_id=company.id, customer_id=customer.id, sender="bot", message=help_message))
        except Exception as e:
            print(f"Error enviando mensaje de ayuda: {str(e)}")
        return {"message": "No products parsed"}