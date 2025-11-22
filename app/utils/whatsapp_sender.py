# utils/whatsapp_sender.py - Utilidad para enviar mensajes de WhatsApp
# Este archivo proporciona una interfaz para enviar mensajes a través de WhatsApp
# Actualmente es un placeholder que imprime mensajes en consola
# En producción, se integraría con APIs como WhatsApp Cloud o Twilio

def send_whatsapp_message(phone_number: str, message: str):
    """
    Enviar un mensaje a un número de teléfono por WhatsApp.

    En una implementación real, esta función se conectaría a la API de WhatsApp
    para enviar el mensaje. Por ahora, es un placeholder que imprime
    el mensaje en consola para fines de desarrollo y testing.

    Args:
        phone_number (str): Número de teléfono del destinatario
        message (str): Contenido del mensaje a enviar

    Returns:
        bool: True si el mensaje se envió correctamente, False en caso de error
    """
    try:
        # En implementación real: usar API de WhatsApp para enviar el mensaje
        print(f"📩 Enviando mensaje a {phone_number}:")
        print(message)
        return True
    except Exception as e:
        # Manejar errores sin romper el flujo principal
        print(f"Error enviando mensaje a {phone_number}: {str(e)}")
        return False