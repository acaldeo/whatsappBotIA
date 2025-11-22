from fastapi import APIRouter
from app.utils.whatsapp_service import send_whatsapp_message

# Creamos el router específico para pedidos
router = APIRouter(prefix="/pedidos", tags=["Pedidos"])

@router.post("/")
async def registrar_pedido(pedido: dict):
    """
    Registra un pedido y envía notificación por WhatsApp al comerciante.
    """
    cliente = pedido.get("cliente", "Desconocido")
    total = pedido.get("total", 0)
    productos = pedido.get("productos", [])
    telefono_comerciante = "5493329614782"  # 📱 Cambiar por el número real

    mensaje = f"""
📦 *Nuevo Pedido Recibido*
👤 Cliente: {cliente}
💰 Total: ${total}
🛍️ Productos:
""" + "\n".join([f"- {p}" for p in productos])

    # Enviar notificación al comerciante
    send_whatsapp_message(telefono_comerciante, mensaje)

    return {"status": "ok", "mensaje": "Pedido registrado y notificado al comerciante."}
