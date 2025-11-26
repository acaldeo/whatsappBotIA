# core/settings.py - Configuración multicanal
import os
from typing import Optional
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # ⚙️ Configuración general
    APP_NAME: str = "Multichannel Bot API"
    
    # 🔐 Configuración JWT
    JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 1
    
    # 🗄️ Base de datos
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./multichannel_bot.db")
    
    # 📱 WhatsApp (UltraMsg)
    ULTRAMSG_INSTANCE_ID: str = os.getenv("ULTRAMSG_INSTANCE_ID", "instance149422")
    ULTRAMSG_TOKEN: str = os.getenv("ULTRAMSG_TOKEN", "51s2xovfkp2j8u5j")
    
    # ✈️ Telegram
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
    
    # 💬 Messenger
    MESSENGER_PAGE_ACCESS_TOKEN: str = os.getenv("MESSENGER_PAGE_ACCESS_TOKEN", "YOUR_PAGE_ACCESS_TOKEN")
    MESSENGER_VERIFY_TOKEN: str = os.getenv("MESSENGER_VERIFY_TOKEN", "YOUR_VERIFY_TOKEN")
    
    # 📟 SMS (Twilio)
    TWILIO_ACCOUNT_SID: str = os.getenv("TWILIO_ACCOUNT_SID", "YOUR_TWILIO_ACCOUNT_SID")
    TWILIO_AUTH_TOKEN: str = os.getenv("TWILIO_AUTH_TOKEN", "YOUR_TWILIO_AUTH_TOKEN")
    TWILIO_PHONE_NUMBER: str = os.getenv("TWILIO_PHONE_NUMBER", "YOUR_TWILIO_PHONE_NUMBER")
    
    # 🤖 IA
    AI_API_KEY: str = os.getenv("AI_API_KEY", "your_ai_api_key")
    
    # 🌐 URLs internas
    CORE_API_URL: str = os.getenv("CORE_API_URL", "http://localhost:8000")

settings = Settings()