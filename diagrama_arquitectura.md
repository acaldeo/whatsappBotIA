# 🏗️ Diagrama de Arquitectura Multicanal

## Arquitectura Final

```
                    CANALES DE COMUNICACIÓN
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │ 📱 WhatsApp │ │ ✈️ Telegram │ │ 💻 WebChat  │ │ 💬 Messenger│ │   📟 SMS    │
    │   Business  │ │   Bot API   │ │  WebSocket  │ │   Platform  │ │   Twilio    │
    └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
           │               │               │               │               │
           │               │               │               │               │
           ▼               ▼               ▼               ▼               ▼
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │  WhatsApp   │ │  Telegram   │ │   WebChat   │ │  Messenger  │ │     SMS     │
    │   Adapter   │ │   Adapter   │ │   Adapter   │ │   Adapter   │ │   Adapter   │
    └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘ └─────────────┘
           │               │               │               │               │
           └───────────────┼───────────────┼───────────────┼───────────────┘
                           │               │               │
                           ▼               ▼               ▼
                    ┌─────────────────────────────────────────┐
                    │           UNIFIED MESSAGE               │
                    │  {sender_id, channel, message, ...}    │
                    └─────────────────────────────────────────┘
                                           │
                                           ▼
                    ┌─────────────────────────────────────────┐
                    │         CORE API ENDPOINTS              │
                    │      POST /events/message               │
                    │      POST /events/order                 │
                    └─────────────────────────────────────────┘
                                           │
                                           ▼
                    ┌─────────────────────────────────────────┐
                    │        MESSAGE ROUTER                   │
                    │   - Detectar comandos                   │
                    │   - Procesar pedidos                    │
                    │   - Consultar estados                   │
                    │   - Respuestas automáticas              │
                    └─────────────────────────────────────────┘
                                           │
                                           ▼
                    ┌─────────────────────────────────────────┐
                    │        UNIFIED RESPONSE                 │
                    │  {reply_text, actions, metadata}       │
                    └─────────────────────────────────────────┘
                                           │
                           ┌───────────────┼───────────────┐
                           │               │               │
                           ▼               ▼               ▼
                    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
                    │   BUSINESS  │ │ NOTIFICATION│ │   DATABASE  │
                    │    LOGIC    │ │   SERVICE   │ │   STORAGE   │
                    │             │ │             │ │             │
                    │ - Pedidos   │ │ - Comercios │ │ - Clientes  │
                    │ - Productos │ │ - Clientes  │ │ - Pedidos   │
                    │ - Clientes  │ │ - Estados   │ │ - Productos │
                    └─────────────┘ └─────────────┘ └─────────────┘
```

## Flujo de Datos

### 1. Mensaje Entrante
```
Canal → Webhook → Adaptador → UnifiedMessage → Core → MessageRouter
```

### 2. Procesamiento
```
MessageRouter → Business Logic → Database → UnifiedResponse
```

### 3. Respuesta Saliente
```
UnifiedResponse → Adaptador → Canal específico → Usuario
```

## Componentes Clave

### 🔌 Adaptadores
- **Responsabilidad**: Convertir formatos específicos ↔ formato unificado
- **Ubicación**: `/adapters/*.py`
- **Función**: Desacoplar canales del core

### 🧠 Core
- **Responsabilidad**: Lógica de negocio sin conocer canales
- **Ubicación**: `/core/message_router.py`
- **Función**: Procesar mensajes unificados

### 📊 Modelos Unificados
- **UnifiedMessage**: Formato estándar de entrada
- **UnifiedResponse**: Formato estándar de salida
- **MessageProcessingResult**: Resultado del procesamiento

### 🔧 Servicios
- **NotificationService**: Notificaciones multicanal
- **BusinessLogic**: Lógica de pedidos y productos

## Ventajas de la Arquitectura

### ✅ Escalabilidad
- Agregar nuevos canales sin modificar el core
- Cada adaptador es independiente
- Fácil mantenimiento por componente

### ✅ Flexibilidad
- Cambiar proveedores sin afectar la lógica
- Personalizar respuestas por canal
- Soporte para diferentes formatos

### ✅ Testabilidad
- Cada componente se puede testear por separado
- Mocks fáciles para adaptadores
- Core independiente de canales

### ✅ Mantenibilidad
- Separación clara de responsabilidades
- Código reutilizable
- Fácil debugging por canal

## Extensibilidad Futura

### 📧 Email
```python
# adapters/email_adapter.py
class EmailAdapter:
    def convert_to_unified(self, email_payload):
        return UnifiedMessage(
            sender_id=email_payload["from"],
            channel="email",
            message=email_payload["body"]
        )
```

### 🎮 Discord
```python
# adapters/discord_adapter.py
class DiscordAdapter:
    def convert_to_unified(self, discord_payload):
        return UnifiedMessage(
            sender_id=discord_payload["author"]["id"],
            channel="discord", 
            message=discord_payload["content"]
        )
```

### 📞 Voice
```python
# adapters/voice_adapter.py
class VoiceAdapter:
    def convert_to_unified(self, voice_payload):
        # Convertir audio a texto
        text = speech_to_text(voice_payload["audio"])
        return UnifiedMessage(
            sender_id=voice_payload["caller_id"],
            channel="voice",
            message=text
        )
```