# 🚀 API Multicanal - Arquitectura Basada en Adaptadores

## 📋 Descripción

Esta API ha sido refactorizada de una implementación específica de WhatsApp a una **arquitectura multicanal basada en adaptadores**. Ahora puede conectarse a cualquier canal de mensajería sin modificar el core de la aplicación.

## 🏗️ Arquitectura

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│   📱 WhatsApp   │  │   ✈️ Telegram   │  │   💻 WebChat    │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                       │                       │
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│ 💬 Messenger    │  │    📟 SMS       │  │   📧 Email      │
└─────────────────┘  └─────────────────┘  └─────────────────┘
         │                       │                       │
         └───────────────────────┼───────────────────────┘
                                 │
                    ┌─────────────────────┐
                    │    ADAPTADORES      │
                    │  /adapters/*.py     │
                    └─────────────────────┘
                                 │
                    ┌─────────────────────┐
                    │   API CORE          │
                    │ /routers/events.py  │
                    │ /core/message_router│
                    └─────────────────────┘
                                 │
                    ┌─────────────────────┐
                    │   BASE DE DATOS     │
                    │   SQLite/PostgreSQL │
                    └─────────────────────┘
```

## 📁 Estructura del Proyecto

```
whatsapp_bot/
├── adapters/                    # 🔌 Adaptadores para cada canal
│   ├── whatsapp_adapter.py     # WhatsApp Business API / UltraMsg
│   ├── telegram_adapter.py     # Telegram Bot API
│   ├── webchat_adapter.py      # WebSocket + HTTP para chat web
│   ├── messenger_adapter.py    # Facebook Messenger Platform
│   └── sms_adapter.py          # SMS via Twilio
├── core/                       # 🧠 Lógica central
│   ├── message_router.py       # Router de mensajes unificados
│   └── settings.py             # Configuración multicanal
├── models/                     # 📊 Modelos unificados
│   └── unified_models.py       # UnifiedMessage, UnifiedResponse
├── routers/                    # 🛣️ Endpoints internos
│   └── events.py               # POST /events/message
├── services/                   # 🔧 Servicios auxiliares
│   └── notification_service.py # Notificaciones multicanal
├── app/                        # 📦 Código existente (compatibilidad)
│   ├── routes/                 # Endpoints legacy
│   ├── utils/                  # Utilidades existentes
│   ├── models.py               # Modelos de BD existentes
│   └── ...
└── main.py                     # 🚀 Aplicación principal
```

## 🔄 Flujo de Mensajes

1. **Canal** envía mensaje → **Adaptador** específico
2. **Adaptador** convierte payload → **UnifiedMessage**
3. **Adaptador** envía UnifiedMessage → **Core API** (`POST /events/message`)
4. **MessageRouter** procesa mensaje → **UnifiedResponse**
5. **Adaptador** recibe respuesta → convierte a formato del canal
6. **Adaptador** envía respuesta → **Canal**

## 📨 Modelos Unificados

### UnifiedMessage
```python
{
    "sender_id": "1234567890",           # ID único del remitente
    "channel": "whatsapp",               # Canal origen
    "message": "2 pizza napolitana",     # Contenido del mensaje
    "timestamp": "2024-01-15T10:30:00Z", # Timestamp
    "raw_payload": {...}                 # Payload original del canal
}
```

### UnifiedResponse
```python
{
    "reply_text": "Pedido registrado correctamente",
    "actions": [                         # Opcional: botones, quick replies
        {"type": "button", "title": "Ver estado", "payload": "status"}
    ],
    "metadata": {                        # Opcional: datos adicionales
        "order_id": 123,
        "total": 25.50
    }
}
```

## 🔌 Endpoints por Canal

### WhatsApp
- **Webhook**: `POST /adapters/whatsapp/webhook`
- **Formato**: UltraMsg, WhatsApp Cloud API, personalizado

### Telegram
- **Webhook**: `POST /adapters/telegram/webhook`
- **Formato**: Telegram Bot API

### WebChat
- **WebSocket**: `WS /adapters/webchat/ws`
- **HTTP**: `POST /adapters/webchat/message`

### Messenger
- **Webhook**: `POST /adapters/messenger/webhook`
- **Verificación**: `GET /adapters/messenger/webhook`

### SMS
- **Webhook**: `POST /adapters/sms/webhook`
- **Proveedor**: Twilio

## ⚙️ Configuración

### Variables de Entorno

```bash
# General
APP_NAME="Multichannel Bot API"
DATABASE_URL="sqlite:///./multichannel_bot.db"

# WhatsApp (UltraMsg)
ULTRAMSG_INSTANCE_ID="instance149422"
ULTRAMSG_TOKEN="your_token"

# Telegram
TELEGRAM_BOT_TOKEN="your_bot_token"

# Messenger
MESSENGER_PAGE_ACCESS_TOKEN="your_page_token"
MESSENGER_VERIFY_TOKEN="your_verify_token"

# SMS (Twilio)
TWILIO_ACCOUNT_SID="your_account_sid"
TWILIO_AUTH_TOKEN="your_auth_token"
TWILIO_PHONE_NUMBER="+1234567890"
```

## 🚀 Instalación y Uso

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Configurar variables de entorno
```bash
cp .env.example .env
# Editar .env con tus credenciales
```

### 3. Ejecutar la aplicación
```bash
uvicorn main:app --reload --port 8000
```

### 4. Verificar endpoints
- **Documentación**: http://localhost:8000/docs
- **Canales**: http://localhost:8000/channels
- **Salud**: http://localhost:8000/health

## 📝 Cómo Agregar un Nuevo Canal

### 1. Crear adaptador
```python
# adapters/nuevo_canal_adapter.py
from fastapi import APIRouter
from models.unified_models import UnifiedMessage, UnifiedResponse

router = APIRouter()

class NuevoCanalAdapter:
    def __init__(self):
        self.channel = "nuevo_canal"
        self.api_url = "http://localhost:8000/events/message"
    
    def convert_to_unified(self, payload, api_key):
        return UnifiedMessage(
            sender_id=payload["sender"],
            channel=self.channel,
            message=payload["text"],
            timestamp=datetime.utcnow(),
            raw_payload=payload
        )
    
    def send_message(self, sender_id, message):
        # Implementar envío específico del canal
        pass

@router.post("/nuevo_canal/webhook")
async def webhook(payload: dict):
    # Implementar lógica del webhook
    pass
```

### 2. Registrar en main.py
```python
from adapters.nuevo_canal_adapter import router as nuevo_canal_router

app.include_router(nuevo_canal_router, prefix="/adapters", tags=["nuevo-canal"])
```

### 3. Actualizar configuración
```python
# core/settings.py
NUEVO_CANAL_API_KEY: str = os.getenv("NUEVO_CANAL_API_KEY", "default")
```

## 🧪 Testing con Postman

### 1. WhatsApp Webhook
```json
POST /adapters/whatsapp/webhook
{
    "from": "1234567890",
    "body": "2 pizza napolitana 1 gaseosa",
    "api_key": "test_api_key"
}
```

### 2. Telegram Webhook
```json
POST /adapters/telegram/webhook
{
    "message": {
        "from": {"id": 123456789},
        "text": "hola menu"
    }
}
```

### 3. WebChat HTTP
```json
POST /adapters/webchat/message
{
    "sender_id": "user123",
    "message": "estado pedido 5",
    "session_id": "abc123"
}
```

## 🔧 Integración con Proveedores Reales

### WhatsApp Cloud API
```python
# En whatsapp_adapter.py
def send_message(self, sender_id: str, message: str):
    url = f"https://graph.facebook.com/v18.0/{phone_number_id}/messages"
    headers = {"Authorization": f"Bearer {access_token}"}
    payload = {
        "messaging_product": "whatsapp",
        "to": sender_id,
        "text": {"body": message}
    }
    requests.post(url, json=payload, headers=headers)
```

### Telegram Bot API
```python
# En telegram_adapter.py
def send_message(self, sender_id: str, message: str):
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    payload = {"chat_id": sender_id, "text": message}
    requests.post(url, json=payload)
```

## 📊 Monitoreo y Logs

### Logs por Canal
```python
import logging

logger = logging.getLogger(f"adapter.{self.channel}")
logger.info(f"Message received from {sender_id}: {message}")
```

### Métricas
- Mensajes procesados por canal
- Tiempo de respuesta por adaptador
- Errores por proveedor

## 🔒 Seguridad

### Validación de Webhooks
```python
# Verificar tokens de webhook
def verify_webhook(payload, signature, secret):
    expected = hmac.new(secret.encode(), payload.encode(), hashlib.sha256).hexdigest()
    return hmac.compare_digest(signature, expected)
```

### Rate Limiting
```python
from slowapi import Limiter

limiter = Limiter(key_func=get_remote_address)

@router.post("/webhook")
@limiter.limit("10/minute")
async def webhook(request: Request, payload: dict):
    pass
```

## 🚀 Despliegue

### Docker
```dockerfile
FROM python:3.9-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose
```yaml
version: '3.8'
services:
  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/multichannel
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: multichannel
```

## 📈 Roadmap

- [ ] Soporte para Email
- [ ] Integración con WhatsApp Cloud API
- [ ] Dashboard de métricas
- [ ] Sistema de plantillas
- [ ] Soporte para archivos multimedia
- [ ] Integración con CRM
- [ ] Chatbot con IA

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nuevo-canal`)
3. Commit tus cambios (`git commit -am 'Add nuevo canal'`)
4. Push a la rama (`git push origin feature/nuevo-canal`)
5. Crea un Pull Request

## 📄 Licencia

MIT License - ver archivo LICENSE para detalles.

---

**¡Tu API ahora es completamente multicanal! 🎉**