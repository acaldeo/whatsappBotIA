#!/usr/bin/env python3
# test_multicanal.py - Script para probar la API multicanal

import requests
import json
import time
from datetime import datetime

# Configuración
BASE_URL = "http://localhost:8000"
API_KEY = "test_api_key"

def test_endpoint(method, url, data=None, expected_status=200):
    """Función auxiliar para probar endpoints"""
    print(f"\n🧪 Testing {method} {url}")
    
    try:
        if method == "GET":
            response = requests.get(url)
        elif method == "POST":
            response = requests.post(url, json=data)
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == expected_status:
            print("✅ SUCCESS")
            if response.content:
                result = response.json()
                print(f"Response: {json.dumps(result, indent=2)}")
            return True
        else:
            print("❌ FAILED")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ ERROR: {str(e)}")
        return False

def main():
    print("🚀 Probando API Multicanal")
    print("=" * 50)
    
    # 1. Probar endpoint raíz
    test_endpoint("GET", f"{BASE_URL}/")
    
    # 2. Probar endpoint de canales
    test_endpoint("GET", f"{BASE_URL}/channels")
    
    # 3. Probar endpoint de salud
    test_endpoint("GET", f"{BASE_URL}/health")
    
    # 4. Probar WhatsApp adapter
    whatsapp_payload = {
        "from": "5493329614782",
        "body": "2 pizza napolitana 1 gaseosa",
        "api_key": API_KEY
    }
    test_endpoint("POST", f"{BASE_URL}/adapters/whatsapp/webhook", whatsapp_payload)
    
    # 5. Probar Telegram adapter
    telegram_payload = {
        "message": {
            "from": {"id": 123456789},
            "text": "hola menu"
        }
    }
    test_endpoint("POST", f"{BASE_URL}/adapters/telegram/webhook", telegram_payload)
    
    # 6. Probar WebChat adapter
    webchat_payload = {
        "sender_id": "user123",
        "message": "estado pedido 1",
        "session_id": "abc123"
    }
    test_endpoint("POST", f"{BASE_URL}/adapters/webchat/message", webchat_payload)
    
    # 7. Probar core directamente
    unified_message = {
        "sender_id": "1234567890",
        "channel": "test",
        "message": "gracias",
        "timestamp": datetime.now().isoformat(),
        "raw_payload": {}
    }
    test_endpoint("POST", f"{BASE_URL}/events/message?api_key={API_KEY}", unified_message)
    
    print("\n" + "=" * 50)
    print("🏁 Pruebas completadas")
    print("\n📋 Para probar manualmente:")
    print("1. Abrir http://localhost:8000/docs")
    print("2. Usar Postman con los ejemplos en examples/message_examples.json")
    print("3. Conectar webhooks reales de los proveedores")

if __name__ == "__main__":
    main()