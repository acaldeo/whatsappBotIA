from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime
from ..database import get_db
from .. import crud, schemas, models
from ..utils.auth import get_current_company
from typing import List, Optional

# Crear el router para los endpoints de pedidos
router = APIRouter()

# Endpoint de prueba deshabilitado por conflictos de rutas

@router.get("/", response_model=List[schemas.OrderListItem])
def read_orders(company: models.Company = Depends(get_current_company), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Lista todos los pedidos de la empresa.

    - **company**: Empresa autenticada via API key
    - **skip**: Número de registros a saltar (paginación)
    - **limit**: Número máximo de registros a devolver
    - **db**: Sesión de base de datos

    Retorna una lista de pedidos con información resumida: id, customer, total, status, created_at.
    """
    try:
        # Verificar que la empresa existe
        if not company or not company.id:
            raise HTTPException(status_code=400, detail="Invalid company")

        # Usar consulta directa para evitar problemas con la función CRUD
        orders_query = db.query(models.Order).filter(
            models.Order.company_id == company.id
        )

        # Verificar que la consulta se puede ejecutar
        try:
            orders = orders_query.offset(skip).limit(limit).all()
        except Exception as query_error:
            raise HTTPException(status_code=500, detail=f"Database query error: {str(query_error)}")

        if not orders:
            return []

        result = []
        for order in orders:
            if order is None:
                continue

            # Obtener detalles del cliente por separado para evitar problemas con joinedload
            customer = None
            if order.customer_id:
                try:
                    customer = db.query(models.Customer).filter(
                        models.Customer.id == order.customer_id,
                        models.Customer.company_id == company.id
                    ).first()
                except Exception as customer_error:
                    # Log del error pero continuar
                    customer = None

            customer_name = customer.name if customer else "Cliente desconocido"

            result.append(schemas.OrderListItem(
                id=order.id,
                customer=customer_name,
                total=order.total,
                status=order.status,
                deposit_required=order.deposit_required,
                deposit_percentage=order.deposit_percentage,
                deposit_paid=order.deposit_paid,
                deposit_payment_date=order.deposit_payment_date,
                deposit_payment_method=order.deposit_payment_method,
                created_at=order.created_at
            ))
        return result
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving orders: {str(e)}")


@router.get("/{order_id}: int", response_model=schemas.OrderDetail)
def read_order(order_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Devuelve el detalle completo de un pedido específico.

    - **order_id**: ID del pedido
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Retorna detalles completos del pedido incluyendo cliente, productos con precios, total y status.
    """
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None or db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order not found")

    # Obtener cliente por separado, verificando que pertenece a la empresa
    customer = None
    if db_order.customer_id:
        customer = db.query(models.Customer).filter(
            models.Customer.id == db_order.customer_id,
            models.Customer.company_id == company.id
        ).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Order customer not found")

    # Obtener items del pedido
    order_items = crud.get_order_items(db, order_id=order_id)

    items = [
        schemas.OrderItemDetail(
            product=item.product.name,
            quantity=item.quantity,
            price=item.price
        ) for item in order_items
    ]

    customer_summary = schemas.CustomerSummary(
        id=customer.id,
        name=customer.name,
        phone_number=customer.phone_number
    )

    return {
        "order_id": db_order.id,
        "total": db_order.total,
        "deposit_required": db_order.deposit_required,
        "deposit_paid": db_order.deposit_paid,
        "deposit_payment_date": db_order.deposit_payment_date,
        "deposit_payment_method": db_order.deposit_payment_method
    }

@router.post("/", response_model=schemas.Order)
def create_order(order: schemas.OrderCreate, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Crea un nuevo pedido.

    - **order**: Datos del pedido a crear, incluyendo items
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Retorna el pedido creado con total y seña calculados.
    """
    # Verificar que el cliente pertenece a la empresa
    customer = crud.get_customer(db, order.customer_id)
    if not customer or customer.company_id != company.id:
        raise HTTPException(status_code=404, detail="Customer not found or does not belong to company")

    return crud.create_order(db, order, company.id)

@router.put("/{order_id}")
def update_order(order_id: int, order_update: schemas.OrderUpdate, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Actualiza un pedido específico.

    - **order_id**: ID del pedido a actualizar
    - **order_update**: Campos a actualizar (status, deposit_amount, deposit_status)
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Retorna un mensaje de confirmación con el ID del pedido y los campos actualizados.
    """
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None:
        raise HTTPException(status_code=404, detail="Order not found")
    if db_order.company_id != company.id:
        raise HTTPException(status_code=403, detail="No autorizado para modificar este pedido")

    # Actualizar los campos proporcionados
    for key, value in order_update.dict(exclude_unset=True).items():
        if value is not None:
            setattr(db_order, key, value)
    db.commit()
    db.refresh(db_order)

    return {
        "message": "Pedido actualizado correctamente",
        "order_id": order_id,
        "updated_fields": order_update.dict(exclude_unset=True)
    }

@router.put("/{order_id}/deposit")
def update_deposit_status(order_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Registra el pago de la seña para un pedido específico.

    - **order_id**: ID del pedido
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Actualiza el deposit_paid a True si el pedido pertenece a la empresa.

    Retorna un mensaje de confirmación.
    """
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None or db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order not found")

    if db_order.deposit_paid:
        raise HTTPException(status_code=400, detail="Deposit already paid")

    # Actualizar el estado de la seña
    db_order.deposit_paid = True
    db_order.deposit_payment_date = datetime.utcnow()
    db.commit()
    db.refresh(db_order)

    return {
        "message": "Seña registrada como pagada",
        "order_id": order_id,
        "deposit_required": db_order.deposit_required
    }

@router.put("/{order_id}/deposit-payment")
def register_deposit_payment(order_id: int, deposit_data: schemas.DepositPayment, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Registra el pago de la seña para un pedido específico.

    - **order_id**: ID del pedido
    - **deposit_data**: Datos del pago de la seña (deposit_paid, deposit_payment_method)
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Valida que la empresa requiere señas, actualiza los campos y retorna el pedido actualizado.
    """
    # Verificar que la empresa requiere señas
    if not company.require_deposit:
        raise HTTPException(status_code=400, detail="Esta empresa no requiere señas.")

    # Verificar que el pedido existe y pertenece a la empresa
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None or db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order not found")

    # Actualizar los campos
    db_order.deposit_paid = deposit_data.deposit_paid
    if deposit_data.deposit_paid:
        db_order.deposit_payment_date = datetime.utcnow()
    else:
        db_order.deposit_payment_date = None
    db_order.deposit_payment_method = deposit_data.deposit_payment_method

    db.commit()
    db.refresh(db_order)

    # Obtener cliente por separado
    customer = None
    if db_order.customer_id:
        customer = db.query(models.Customer).filter(
            models.Customer.id == db_order.customer_id,
            models.Customer.company_id == company.id
        ).first()
    if customer is None:
        raise HTTPException(status_code=404, detail="Order customer not found")

    # Obtener items del pedido
    order_items = crud.get_order_items(db, order_id=order_id)

    items = [
        schemas.OrderItemDetail(
            product=item.product.name,
            quantity=item.quantity,
            price=item.price
        ) for item in order_items
    ]

    customer_summary = schemas.CustomerSummary(
        id=customer.id,
        name=customer.name,
        phone_number=customer.phone_number
    )

    return schemas.OrderDetail(
        id=db_order.id,
        customer=customer_summary,
        items=items,
        total=db_order.total,
        status=db_order.status,
        deposit_required=db_order.deposit_required,
        deposit_percentage=db_order.deposit_percentage,
        deposit_paid=db_order.deposit_paid,
        deposit_payment_date=db_order.deposit_payment_date,
        deposit_payment_method=db_order.deposit_payment_method,
        created_at=db_order.created_at
    )

@router.put("/{order_id}/confirm-deposit")
def confirm_deposit_payment(order_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Confirma el pago de la seña para un pedido específico.

    - **order_id**: ID del pedido
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Marca el pedido como pagado y opcionalmente notifica al cliente por WhatsApp.
    """
    # Verificar que la empresa requiere señas
    if not company.require_deposit:
        raise HTTPException(status_code=400, detail="Esta empresa no requiere señas.")

    # Verificar que el pedido existe y pertenece a la empresa
    db_order = crud.get_order(db, order_id=order_id)
    if db_order is None or db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order not found")

    if db_order.deposit_paid:
        raise HTTPException(status_code=400, detail="Deposit already paid")

    # Actualizar el estado de la seña
    db_order.deposit_paid = True
    db_order.deposit_payment_date = datetime.utcnow()
    db.commit()
    db.refresh(db_order)

    # Notificar al cliente por WhatsApp
    customer = None
    if db_order.customer_id:
        customer = db.query(models.Customer).filter(
            models.Customer.id == db_order.customer_id,
            models.Customer.company_id == company.id
        ).first()

    if customer:
        confirmation_message = f"✅ Seña confirmada para pedido #{order_id}.\nTotal: ${db_order.total:.2f}.\n¡Gracias por tu pago!"
        try:
            from ..utils.whatsapp_sender import send_whatsapp_message
            send_whatsapp_message(customer.phone_number, confirmation_message)
        except Exception as e:
            print(f"Error enviando confirmación de seña: {str(e)}")

    return {
        "message": "Seña confirmada correctamente",
        "order_id": order_id,
        "deposit_required": db_order.deposit_required,
        "deposit_paid": db_order.deposit_paid,
        "deposit_payment_date": db_order.deposit_payment_date
    }


@router.get("/deposits", response_model=List[schemas.OrderDepositStatus])
def get_orders_by_deposit_status(paid: Optional[bool] = None, company_id: Optional[int] = None, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Consulta pedidos según el estado del pago de seña.

    - **paid**: Si true, devuelve solo pedidos con seña pagada; si false, los pendientes. Opcional.
    - **company_id**: Para filtrar por empresa específica. Opcional, pero debe coincidir con la autenticada.
    - **company**: Empresa autenticada via API key
    - **db**: Sesión de base de datos

    Retorna una lista de pedidos con información relevante.
    """
    if company_id is None:
        target_company_id = company.id
    else:
        if company_id != company.id:
            raise HTTPException(status_code=403, detail="No autorizado para acceder a pedidos de otra empresa")
        target_company_id = company_id

    orders = crud.get_orders_by_deposit_status(db, target_company_id, paid)

    result = []
    for order in orders:
        result.append(schemas.OrderDepositStatus(
            order_id=order.id,
            customer_name=order.customer.name,
            total=order.total,
            deposit_required=order.deposit_required,
            deposit_paid=order.deposit_paid,
            created_at=order.created_at
        ))
    return result
# Temporalmente deshabilitado el endpoint de debug para evitar conflictos de rutas