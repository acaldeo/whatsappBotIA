# crud.py - Funciones CRUD (Create, Read, Update, Delete) para interactuar con la base de datos
# Estas funciones encapsulan las operaciones de base de datos y se usan en los endpoints
# Proporcionan una capa de abstracción entre la lógica de negocio y SQLAlchemy

# Importaciones necesarias para SQLAlchemy y tipos
from sqlalchemy.orm import Session, joinedload
from typing import Optional
from . import models, schemas

# Company CRUD - Operaciones para la entidad Company
def get_companies(db: Session, skip: int = 0, limit: int = 100):
    # Obtener todas las empresas con paginación
    return db.query(models.Company).offset(skip).limit(limit).all()

def get_company_by_api_key(db: Session, api_key: str):
    # Obtener una empresa por su API key (para autenticación)
    return db.query(models.Company).filter(models.Company.api_key == api_key).first()

def get_company(db: Session, company_id: int):
    # Obtener una empresa por ID
    return db.query(models.Company).filter(models.Company.id == company_id).first()

def create_company(db: Session, company: schemas.CompanyCreate):
    # Crear una nueva empresa
    db_company = models.Company(**company.dict())
    db.add(db_company)
    db.commit()
    db.refresh(db_company)
    return db_company

def update_company(db: Session, company_id: int, company_update: schemas.CompanyUpdate):
    # Actualizar una empresa existente
    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if db_company:
        for key, value in company_update.dict(exclude_unset=True).items():
            if value is not None:
                setattr(db_company, key, value)
        db.commit()
        db.refresh(db_company)
    return db_company

def delete_company(db: Session, company_id: int):
    # Eliminar una empresa
    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if db_company:
        db.delete(db_company)
        db.commit()
    return db_company

def update_company_deposit_config(db: Session, company_id: int, require_deposit: bool, deposit_percentage: float, deposit_alias: Optional[str] = None):
    # Actualizar la configuración de seña de una empresa
    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if db_company:
        db_company.require_deposit = require_deposit
        if not require_deposit:
            db_company.deposit_percentage = 0.0
            db_company.deposit_alias = None
        else:
            db_company.deposit_percentage = deposit_percentage
            db_company.deposit_alias = deposit_alias
        db.commit()
        db.refresh(db_company)
    return db_company

def update_company_reminder_config(db: Session, company_id: int, auto_reminders_enabled: bool, reminder_interval_days: int):
    # Actualizar la configuración de recordatorios de una empresa
    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if db_company:
        db_company.auto_reminders_enabled = auto_reminders_enabled
        db_company.reminder_interval_days = reminder_interval_days
        db.commit()
        db.refresh(db_company)
    return db_company

def update_company_response_message(db: Session, company_id: int, response_message: Optional[str]):
    # Actualizar el mensaje de respuesta personalizado de una empresa
    db_company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if db_company:
        db_company.response_message = response_message
        db.commit()
        db.refresh(db_company)
    return db_company

# User CRUD - Operaciones para la entidad User
def get_users(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    # Obtener usuarios de una empresa específica (multi-tenant)
    return db.query(models.User).filter(models.User.company_id == company_id).offset(skip).limit(limit).all()

def get_user(db: Session, user_id: int):
    # Obtener un usuario por ID
    return db.query(models.User).filter(models.User.id == user_id).first()

def get_user_by_username(db: Session, username: str):
    # Obtener un usuario por username (para autenticación JWT)
    return db.query(models.User).filter(models.User.username == username).first()

def create_user(db: Session, user: schemas.UserCreate):
    # Crear un nuevo usuario con hashing de contraseña
    from .utils.jwt_auth import get_password_hash
    db_user = models.User(
        username=user.username,
        name=user.name,
        email=user.email,
        password_hash=get_password_hash(user.password),
        company_id=user.company_id
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

def update_user(db: Session, user_id: int, user_update: schemas.UserBase):
    # Actualizar un usuario
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        for key, value in user_update.dict().items():
            setattr(db_user, key, value)
        db.commit()
        db.refresh(db_user)
    return db_user

def delete_user(db: Session, user_id: int):
    # Eliminar un usuario
    db_user = db.query(models.User).filter(models.User.id == user_id).first()
    if db_user:
        db.delete(db_user)
        db.commit()
    return db_user

# Product CRUD - Operaciones para la entidad Product
def get_products(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    # Obtener productos de una empresa específica
    return db.query(models.Product).filter(models.Product.company_id == company_id).offset(skip).limit(limit).all()

def get_product(db: Session, product_id: int):
    # Obtener un producto por ID
    return db.query(models.Product).filter(models.Product.id == product_id).first()

def get_product_by_name(db: Session, company_id: int, name: str):
    # Obtener un producto por nombre dentro de una empresa (usado en el webhook)
    return db.query(models.Product).filter(models.Product.company_id == company_id, models.Product.name == name).first()

def create_product(db: Session, product: schemas.ProductCreate, company_id: int):
    # Verificar que no exista un producto con el mismo nombre en la empresa
    existing_product = get_product_by_name(db, company_id, product.name)
    if existing_product:
        return None  # Indicar que ya existe
    # Crear un nuevo producto
    db_product = models.Product(**product.dict(), company_id=company_id)
    db.add(db_product)
    db.commit()
    db.refresh(db_product)
    return db_product

def update_product(db: Session, product_id: int, product_update: schemas.ProductUpdate, company_id: int):
    # Actualizar un producto, verificando que pertenece a la empresa
    db_product = db.query(models.Product).filter(models.Product.id == product_id, models.Product.company_id == company_id).first()
    if db_product:
        # Verificar unicidad del nombre si se está actualizando
        if product_update.name and product_update.name != db_product.name:
            existing_product = get_product_by_name(db, company_id, product_update.name)
            if existing_product:
                from fastapi import HTTPException
                raise HTTPException(status_code=400, detail="Ya existe un producto con ese nombre en la empresa")
        for key, value in product_update.dict(exclude_unset=True).items():
            setattr(db_product, key, value)
        db.commit()
        db.refresh(db_product)
    return db_product

def delete_product(db: Session, product_id: int, company_id: int):
    # Eliminar un producto, verificando que pertenece a la empresa
    db_product = db.query(models.Product).filter(models.Product.id == product_id, models.Product.company_id == company_id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
    return db_product

# Customer CRUD - Operaciones para la entidad Customer
def get_customers(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    # Obtener clientes de una empresa específica
    return db.query(models.Customer).filter(models.Customer.company_id == company_id).offset(skip).limit(limit).all()

def get_customer(db: Session, customer_id: int):
    # Obtener un cliente por ID
    return db.query(models.Customer).filter(models.Customer.id == customer_id).first()

def get_customer_by_phone(db: Session, company_id: int, phone_number: str):
    # Obtener un cliente por número de teléfono dentro de una empresa (usado en el webhook)
    return db.query(models.Customer).filter(models.Customer.company_id == company_id, models.Customer.phone_number == phone_number).first()

def check_phone_exists(db: Session, company_id: int, phone_number: str, exclude_customer_id: int = None):
    # Verificar si ya existe un cliente con el mismo número de teléfono en la empresa
    query = db.query(models.Customer).filter(
        models.Customer.company_id == company_id,
        models.Customer.phone_number == phone_number
    )
    if exclude_customer_id:
        query = query.filter(models.Customer.id != exclude_customer_id)
    return query.first() is not None

def create_customer(db: Session, customer: schemas.CustomerCreate, company_id: int):
    # Crear un nuevo cliente
    # Verificar que el teléfono no exista ya en la empresa
    if check_phone_exists(db, company_id, customer.phone_number):
        return None  # Indicar que ya existe

    db_customer = models.Customer(**customer.dict(), company_id=company_id)
    db.add(db_customer)
    db.commit()
    db.refresh(db_customer)
    return db_customer

def update_customer(db: Session, customer_id: int, customer_update: schemas.CustomerUpdate, company_id: int):
    # Actualizar un cliente verificando que pertenece a la empresa
    db_customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id,
        models.Customer.company_id == company_id
    ).first()

    if db_customer:
        for key, value in customer_update.dict(exclude_unset=True).items():
            if value is not None:
                setattr(db_customer, key, value)
        db.commit()
        db.refresh(db_customer)
    return db_customer

def delete_customer(db: Session, customer_id: int, company_id: int):
    # Eliminar un cliente verificando que pertenece a la empresa
    db_customer = db.query(models.Customer).filter(
        models.Customer.id == customer_id,
        models.Customer.company_id == company_id
    ).first()
    if db_customer:
        db.delete(db_customer)
        db.commit()
    return db_customer

# Order CRUD - Operaciones para la entidad Order
def get_orders(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    # Obtener pedidos de una empresa específica
    return db.query(models.Order).filter(models.Order.company_id == company_id).offset(skip).limit(limit).all()

def get_order(db: Session, order_id: int):
    # Obtener un pedido por ID
    return db.query(models.Order).filter(models.Order.id == order_id).first()

def create_order(db: Session, order: schemas.OrderCreate, company_id: int):
    # Obtener la empresa
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Calcular el total del pedido
    total_amount = sum(item.quantity * item.unit_price for item in order.items)

    # Verificar que los productos existen y pertenecen a la empresa
    for item in order.items:
        product = db.query(models.Product).filter(
            models.Product.id == item.product_id,
            models.Product.company_id == company_id
        ).first()
        if not product:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail=f"Producto {item.product_id} no encontrado o no pertenece a la empresa")

    # Calcular seña si es requerida
    deposit_required = company.require_deposit
    deposit_percentage = company.deposit_percentage if deposit_required else 0.0
    deposit_amount = total_amount * (deposit_percentage / 100) if deposit_required else 0.0

    # Crear el pedido
    db_order = models.Order(
        company_id=order.company_id,
        customer_id=order.customer_id,
        total=total_amount,
        deposit_required=deposit_amount,  # Monto de la seña
        deposit_percentage=deposit_percentage,
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # Crear los items del pedido
    for item in order.items:
        db_order_item = models.OrderItem(
            order_id=db_order.id,
            product_id=item.product_id,
            quantity=item.quantity,
            price=item.unit_price
        )
        db.add(db_order_item)
    db.commit()

    return db_order

def update_order(db: Session, order_id: int, order_update: schemas.OrderBase):
    # Actualizar un pedido
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if db_order:
        for key, value in order_update.dict().items():
            setattr(db_order, key, value)
        db.commit()
        db.refresh(db_order)
    return db_order

def delete_order(db: Session, order_id: int):
    # Eliminar un pedido
    db_order = db.query(models.Order).filter(models.Order.id == order_id).first()
    if db_order:
        db.delete(db_order)
        db.commit()
    return db_order

def get_orders_with_details(db: Session, company_id: int, skip: int = 0, limit: int = 100):
    # Obtener pedidos con detalles de cliente y productos
    orders = db.query(models.Order).options(
        joinedload(models.Order.customer),
        joinedload(models.Order.order_items).joinedload(models.OrderItem.product)
    ).filter(models.Order.company_id == company_id).offset(skip).limit(limit).all()
    return orders

def get_order_with_details(db: Session, order_id: int):
    # Obtener un pedido específico con detalles
    order = db.query(models.Order).options(
        joinedload(models.Order.customer),
        joinedload(models.Order.order_items).joinedload(models.OrderItem.product)
    ).filter(models.Order.id == order_id).first()
    return order

def get_order_by_id_and_company(db: Session, order_id: int, company_id: int):
    # Obtener un pedido por ID y company_id
    return db.query(models.Order).filter(models.Order.id == order_id, models.Order.company_id == company_id).first()

def get_latest_order_for_customer(db: Session, customer_id: int, company_id: int):
    # Obtener el último pedido de un cliente en una empresa, ordenado por fecha de creación
    return db.query(models.Order).filter(models.Order.customer_id == customer_id, models.Order.company_id == company_id).order_by(models.Order.created_at.desc()).first()
def get_orders_by_deposit_status(db: Session, company_id: int, paid: Optional[bool] = None):
    # Obtener pedidos filtrados por estado de seña y empresa
    query = db.query(models.Order).join(models.Customer).filter(models.Order.company_id == company_id)
    if paid is not None:
        query = query.filter(models.Order.deposit_paid == paid)
    return query.all()

# OrderItem CRUD - Operaciones para la entidad OrderItem
def get_order_items(db: Session, order_id: int = None, skip: int = 0, limit: int = 100):
    # Obtener items de pedido, opcionalmente filtrados por order_id
    query = db.query(models.OrderItem)
    if order_id:
        query = query.filter(models.OrderItem.order_id == order_id)
    return query.offset(skip).limit(limit).all()

def get_order_item(db: Session, order_item_id: int):
    # Obtener un item de pedido por ID
    return db.query(models.OrderItem).filter(models.OrderItem.id == order_item_id).first()

def create_order_item(db: Session, order_item: schemas.OrderItemCreate):
    # Crear un nuevo item de pedido
    db_order_item = models.OrderItem(**order_item.dict())
    db.add(db_order_item)
    db.commit()
    db.refresh(db_order_item)
    return db_order_item

def update_order_item(db: Session, order_item_id: int, order_item_update: schemas.OrderItemBase):
    # Actualizar un item de pedido
    db_order_item = db.query(models.OrderItem).filter(models.OrderItem.id == order_item_id).first()
    if db_order_item:
        for key, value in order_item_update.dict().items():
            setattr(db_order_item, key, value)
        db.commit()
        db.refresh(db_order_item)
    return db_order_item

def delete_order_item(db: Session, order_item_id: int):
    # Eliminar un item de pedido
    db_order_item = db.query(models.OrderItem).filter(models.OrderItem.id == order_item_id).first()
    if db_order_item:
        db.delete(db_order_item)
        db.commit()
    return db_order_item

# ChatMessage CRUD - Operaciones para la entidad ChatMessage
def get_chat_messages(db: Session, company_id: int, customer_id: int = None, skip: int = 0, limit: int = 100):
    # Obtener mensajes de chat de una empresa, opcionalmente filtrados por cliente
    query = db.query(models.ChatMessage).filter(models.ChatMessage.company_id == company_id)
    if customer_id:
        query = query.filter(models.ChatMessage.customer_id == customer_id)
    return query.offset(skip).limit(limit).all()

def create_chat_message(db: Session, chat_message: schemas.ChatMessageCreate):
    # Crear un nuevo mensaje de chat
    db_chat_message = models.ChatMessage(**chat_message.dict())
    db.add(db_chat_message)
    db.commit()
    db.refresh(db_chat_message)
    return db_chat_message

# ReminderLog CRUD - Operaciones para la entidad ReminderLog
def create_reminder_log(db: Session, reminder_log: schemas.ReminderLogCreate):
    # Crear un nuevo log de recordatorio
    db_reminder_log = models.ReminderLog(**reminder_log.dict())
    db.add(db_reminder_log)
    db.commit()
    db.refresh(db_reminder_log)
    return db_reminder_log

def get_orders_pending_deposits(db: Session, company_id: int, interval_days: int):
    # Obtener pedidos con seña pendiente que no han recibido recordatorio en los últimos interval_days días
    from datetime import datetime, timedelta
    cutoff_date = datetime.utcnow() - timedelta(days=interval_days)
    query = db.query(models.Order).join(models.Customer).filter(
        models.Order.company_id == company_id,
        models.Order.deposit_paid == False,
        models.Order.deposit_required > 0
    )
    # Excluir pedidos que ya tienen un recordatorio reciente
    subquery = db.query(models.ReminderLog.order_id).filter(
        models.ReminderLog.company_id == company_id,
        models.ReminderLog.sent_at >= cutoff_date
    )
    query = query.filter(~models.Order.id.in_(subquery))
    return query.all()

def send_whatsapp_message(customer_name: str, message: str):
    # Simulación del envío de mensaje por WhatsApp
    # En una implementación real, esto se conectaría a la API de WhatsApp
    print(f"Simulando envío de WhatsApp a {customer_name}: {message}")
    return True  # Simular éxito