import requests

# Configuración de tu instancia UltraMsg
ULTRAMSG_INSTANCE_ID = "instance149422"
ULTRAMSG_TOKEN = "51s2xovfkp2j8u5j"
ULTRAMSG_URL = f"https://api.ultramsg.com/{ULTRAMSG_INSTANCE_ID}/messages/chat"

def send_whatsapp_message(phone: str, message: str):
    """
    Envía un mensaje de WhatsApp usando UltraMsg.
    Args:
        phone (str): Número en formato internacional (ej. '5493329614782')
        message (str): Texto del mensaje
    """
    payload = {
        "token": ULTRAMSG_TOKEN,
        "to": phone,
        "body": message
    }

    response = requests.post(ULTRAMSG_URL, data=payload)
    if response.status_code == 200:
        print("✅ Mensaje enviado correctamente")
    else:
        print("❌ Error al enviar mensaje:", response.text)
