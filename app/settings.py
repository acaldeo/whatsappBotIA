# settings.py - Configuración de la aplicación
# Este archivo contiene las configuraciones globales como claves secretas para JWT

import os
from typing import Optional
from pydantic_settings import BaseSettings

# Configuración JWT
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 1  # Token expira en 1 hora

# Configuración de base de datos
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./whatsapp_bot.db")

# Configuración de WhatsApp (placeholder)
WHATSAPP_API_KEY = os.getenv("WHATSAPP_API_KEY", "your_whatsapp_api_key")

# Configuración de IA (placeholder)
AI_API_KEY = os.getenv("AI_API_KEY", "your_ai_api_key")


class Settings(BaseSettings):
    # ⚙️ Configuración general
    APP_NAME: str = "WhatsApp Bot API"

    # 🔐 Configuración UltraMsg
    ULTRAMSG_INSTANCE_ID: str = "instance149422"
    ULTRAMSG_TOKEN: str = "51s2xovfkp2j8u5j"

settings = Settings()