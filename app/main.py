# main.py - Punto de entrada de la aplicación FastAPI
# Este archivo configura la aplicación principal, crea las tablas de la base de datos
# e incluye todos los routers para los endpoints REST.

from fastapi import FastAPI
from .database import Base, engine
from .models import *  # Import models to register them with Base
# Importamos todos los modelos para que SQLAlchemy los registre con la Base
# Esto es necesario para que Base.metadata.create_all() cree las tablas correspondientes
#importamos la ruta de pedidos para que se registre el router
from app.routes import pedidos

# Crear tablas automáticamente al iniciar la aplicación
# Esto crea todas las tablas definidas en los modelos si no existen
Base.metadata.create_all(bind=engine)

# Crear la instancia de la aplicación FastAPI
# title: Título que aparece en la documentación automática de FastAPI
app = FastAPI(title="WhatsApp Bot API")

# Include routers - Incluir todos los routers de endpoints
# Cada router maneja un conjunto de endpoints relacionados
from .routes import companies, users, products, customers, orders, order_items, chat, reminders, auth

# Registrar cada router con un prefijo y tags para organización
# prefix: Prefijo en la URL (e.g., /companies/)
# tags: Etiquetas para agrupar en la documentación
app.include_router(companies.router, prefix="/companies", tags=["companies"])
app.include_router(users.router, prefix="/users", tags=["users"])
app.include_router(products.router, prefix="/products", tags=["products"])
app.include_router(customers.router, prefix="/customers", tags=["customers"])
app.include_router(orders.router, prefix="/orders", tags=["orders"])
app.include_router(order_items.router, prefix="/order-items", tags=["order-items"])
app.include_router(chat.router, prefix="/chat", tags=["chat"])
app.include_router(reminders.router, prefix="/reminders", tags=["reminders"])
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(pedidos.router, tags=["pedidos"])

# Endpoint raíz - Punto de entrada básico para verificar que la API esté funcionando
@app.get("/")
def root():
    """
    Endpoint raíz de la API.

    Retorna un mensaje de confirmación de que la API está funcionando.
    """
    return {"message": "API del Bot de WhatsApp lista 🚀"}
