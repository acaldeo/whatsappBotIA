# main.py - Aplicación FastAPI multicanal
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# Importar base de datos y modelos existentes
from app.database import Base, engine
from app.models import *

# Importar routers existentes (mantenemos compatibilidad)
from app.routes import companies, users, products, customers, orders, order_items, reminders, auth

# Importar nuevos routers multicanal
from routers.events import router as events_router
from adapters.whatsapp_adapter import router as whatsapp_router
from adapters.telegram_adapter import router as telegram_router
from adapters.webchat_adapter import router as webchat_router
from adapters.messenger_adapter import router as messenger_router
from adapters.sms_adapter import router as sms_router

# Crear tablas automáticamente
Base.metadata.create_all(bind=engine)

# Crear aplicación FastAPI
app = FastAPI(
    title="Multichannel Bot API",
    description="API multicanal para bots de mensajería con arquitectura basada en adaptadores",
    version="2.0.0"
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ========== ROUTERS EXISTENTES (Compatibilidad) ==========
app.include_router(companies.router, prefix="/companies", tags=["companies"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(customers.router, prefix="/customers", tags=["customers"])
app.include_router(orders.router, prefix="/orders", tags=["orders"])
app.include_router(order_items.router, prefix="/order-items", tags=["order-items"])
app.include_router(reminders.router, prefix="/reminders", tags=["reminders"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])

# ========== NUEVOS ROUTERS MULTICANAL ==========
# Core - Endpoints internos
app.include_router(events_router, tags=["core-events"])

# Adaptadores - Webhooks externos
app.include_router(whatsapp_router, prefix="/adapters", tags=["whatsapp-adapter"])
app.include_router(telegram_router, prefix="/adapters", tags=["telegram-adapter"])
app.include_router(webchat_router, prefix="/adapters", tags=["webchat-adapter"])
app.include_router(messenger_router, prefix="/adapters", tags=["messenger-adapter"])
app.include_router(sms_router, prefix="/adapters", tags=["sms-adapter"])

@app.get("/")
def root():
    """
    Endpoint raíz de la API multicanal.
    """
    return {
        "message": "🚀 Multichannel Bot API v2.0",
        "architecture": "adapter-based",
        "supported_channels": [
            "whatsapp",
            "telegram", 
            "webchat",
            "messenger",
            "sms"
        ],
        "endpoints": {
            "core": "/events/*",
            "adapters": "/adapters/*",
            "legacy": "/companies, /users, /products, etc."
        }
    }

@app.get("/channels")
def list_channels():
    """
    Lista todos los canales soportados y sus endpoints.
    """
    return {
        "channels": {
            "whatsapp": {
                "webhook": "/adapters/whatsapp/webhook",
                "description": "WhatsApp Business API / UltraMsg"
            },
            "telegram": {
                "webhook": "/adapters/telegram/webhook", 
                "description": "Telegram Bot API"
            },
            "webchat": {
                "websocket": "/adapters/webchat/ws",
                "http": "/adapters/webchat/message",
                "description": "WebSocket y HTTP para chat web"
            },
            "messenger": {
                "webhook": "/adapters/messenger/webhook",
                "verify": "/adapters/messenger/webhook (GET)",
                "description": "Facebook Messenger Platform"
            },
            "sms": {
                "webhook": "/adapters/sms/webhook",
                "description": "SMS via Twilio"
            }
        }
    }