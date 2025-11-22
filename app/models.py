# models.py - Definición de los modelos de base de datos con SQLAlchemy
# Cada clase representa una tabla en la base de datos SQLite
# Los modelos usan el patrón declarative de SQLAlchemy para definir tablas y relaciones

# Importaciones necesarias para SQLAlchemy
from sqlalchemy import Column, Integer, String, Float, Boolean, ForeignKey, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

# Modelo Company - Representa las empresas que usan el bot
# Cada empresa tiene su propio catálogo de productos, clientes y pedidos
class Company(Base):
    __tablename__ = "companies"  # Nombre de la tabla en la base de datos

    # Campos de la tabla
    id = Column(Integer, primary_key=True, index=True)  # Clave primaria, auto-incremental
    name = Column(String, nullable=False)  # Nombre de la empresa (obligatorio)
    whatsapp_number = Column(String, unique=True)  # Número de WhatsApp único por empresa
    api_key = Column(String, unique=True)  # Clave API única para autenticación
    require_deposit = Column(Boolean, default=False)  # Indica si la empresa requiere seña
    deposit_percentage = Column(Float, default=0.0)  # Porcentaje de seña requerido
    deposit_alias = Column(String, nullable=True, default=None)  # Alias para transferencias (ej: Mercado Pago)
    auto_reminders_enabled = Column(Boolean, default=False)  # Activar recordatorios automáticos
    reminder_interval_days = Column(Integer, default=2)  # Días entre recordatorios
    response_message = Column(String, nullable=True, default=None)  # Mensaje de respuesta personalizado
    created_at = Column(DateTime, default=datetime.utcnow)  # Fecha de creación automática

    # Relaciones con otros modelos (bidireccionales)
    # back_populates define la relación inversa
    users = relationship("User", back_populates="company")
    products = relationship("Product", back_populates="company")
    customers = relationship("Customer", back_populates="company")
    orders = relationship("Order", back_populates="company")
    chat_messages = relationship("ChatMessage", back_populates="company")
    reminder_logs = relationship("ReminderLog", back_populates="company")

# Modelo User - Representa los usuarios de cada empresa
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))  # Relación con Company
    username = Column(String, unique=True, nullable=False)  # Nombre de usuario único para login
    name = Column(String, nullable=False)
    email = Column(String, unique=True)  # Email único global
    password_hash = Column(String)  # Hash de la contraseña (para autenticación JWT)
    role = Column(String, default="admin")  # Rol del usuario (admin, user, etc.)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="users")

# Modelo Product - Representa los productos de cada empresa
class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    name = Column(String, nullable=False)
    price = Column(Float, nullable=False)  # Precio del producto
    stock = Column(Integer, nullable=False)  # Cantidad en stock
    is_available = Column(Boolean, default=True)  # Disponibilidad del producto
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="products")
    order_items = relationship("OrderItem", back_populates="product")

# Modelo Customer - Representa los clientes de cada empresa
class Customer(Base):
    __tablename__ = "customers"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    name = Column(String)  # Nombre del cliente (puede ser nulo inicialmente)
    phone_number = Column(String)  # Número de teléfono único por empresa
    last_message = Column(Text)  # Último mensaje recibido del cliente
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="customers")
    orders = relationship("Order", back_populates="customer")
    chat_messages = relationship("ChatMessage", back_populates="customer")

# Modelo Order - Representa los pedidos de cada empresa
class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    total = Column(Float)  # Total del pedido
    status = Column(String, default="pending")  # Estado: pending, confirmed, delivered, etc.
    deposit_required = Column(Float, default=0.0)  # Monto que se debe abonar como seña
    deposit_percentage = Column(Float, default=0.0)  # Porcentaje de seña requerido
    deposit_paid = Column(Boolean, default=False)  # Indica si la seña fue pagada
    deposit_payment_date = Column(DateTime, nullable=True)  # Fecha de pago de la seña
    deposit_payment_method = Column(String, nullable=True)  # Método de pago (ej: efectivo, transferencia)
    raw_message = Column(Text)  # Mensaje original del cliente
    structured = Column(Text)  # Datos estructurados del pedido (JSON como string)
    created_at = Column(DateTime, default=datetime.utcnow)

    company = relationship("Company", back_populates="orders")
    customer = relationship("Customer", back_populates="orders")
    order_items = relationship("OrderItem", back_populates="order")
    reminder_logs = relationship("ReminderLog", back_populates="order")

# Modelo OrderItem - Representa los items individuales de cada pedido
class OrderItem(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    product_id = Column(Integer, ForeignKey("products.id", ondelete="SET NULL"))
    quantity = Column(Integer)  # Cantidad del producto
    price = Column(Float)  # Precio unitario en el momento del pedido

    order = relationship("Order", back_populates="order_items")
    product = relationship("Product", back_populates="order_items")

# Modelo ChatMessage - Representa el historial de mensajes de chat
class ChatMessage(Base):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    company_id = Column(Integer, ForeignKey("companies.id"))
    customer_id = Column(Integer, ForeignKey("customers.id"))
    sender = Column(String)  # "customer" o "bot"
    message = Column(Text)  # Contenido del mensaje
    timestamp = Column(DateTime, default=datetime.utcnow)  # Fecha y hora del mensaje

    company = relationship("Company", back_populates="chat_messages")
    customer = relationship("Customer", back_populates="chat_messages")

# Modelo ReminderLog - Representa el log de recordatorios enviados
class ReminderLog(Base):
    __tablename__ = "reminder_logs"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"))
    company_id = Column(Integer, ForeignKey("companies.id"))
    customer_name = Column(String)  # Nombre del cliente en el momento del envío
    message = Column(Text)  # Mensaje enviado
    sent_at = Column(DateTime, default=datetime.utcnow)  # Fecha y hora del envío

    company = relationship("Company", back_populates="reminder_logs")
    order = relationship("Order", back_populates="reminder_logs")
