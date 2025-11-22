from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models
from ..utils.auth import get_current_company

# Crear el router para los endpoints de items de pedido
router = APIRouter()

@router.get("/", response_model=list[schemas.OrderItem])
def read_order_items(order_id: int = None, company: models.Company = Depends(get_current_company), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Lista los items de pedido de la empresa autenticada.

    Args:
        order_id: ID del pedido para filtrar items (opcional)
        company: Empresa autenticada via API key
        skip: Número de registros a omitir (paginación)
        limit: Número máximo de registros a devolver
        db: Sesión de base de datos

    Returns:
        List[OrderItem]: Lista de items de pedido

    Raises:
        HTTPException 404: Si el pedido no existe o no pertenece a la empresa
    """
    if order_id:
        db_order = crud.get_order(db, order_id=order_id)
        if db_order is None or db_order.company_id != company.id:
            raise HTTPException(status_code=404, detail="Order not found")
    order_items = crud.get_order_items(db, order_id=order_id, skip=skip, limit=limit)
    return order_items

@router.get("/{order_item_id}", response_model=schemas.OrderItem)
def read_order_item(order_item_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Obtiene un item de pedido específico de la empresa autenticada.

    Args:
        order_item_id: ID del item de pedido a obtener
        company: Empresa autenticada via API key
        db: Sesión de base de datos

    Returns:
        OrderItem: Datos del item de pedido

    Raises:
        HTTPException 404: Si el item no existe o no pertenece a la empresa
    """
    db_order_item = crud.get_order_item(db, order_item_id=order_item_id)
    if db_order_item is None:
        raise HTTPException(status_code=404, detail="Order item not found")
    db_order = crud.get_order(db, order_id=db_order_item.order_id)
    if db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order item not found")
    return db_order_item

@router.post("/", response_model=schemas.OrderItem)
def create_order_item(order_item: schemas.OrderItemCreate, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Crea un nuevo item de pedido para la empresa autenticada.

    Args:
        order_item: Datos del item de pedido a crear
        company: Empresa autenticada via API key
        db: Sesión de base de datos

    Returns:
        OrderItem: Datos del item de pedido creado

    Raises:
        HTTPException 404: Si el pedido no existe o no pertenece a la empresa
    """
    # Check if the order belongs to the company
    db_order = crud.get_order(db, order_id=order_item.order_id)
    if db_order is None or db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order not found")
    return crud.create_order_item(db=db, order_item=order_item)

@router.put("/{order_item_id}", response_model=schemas.OrderItem)
def update_order_item(order_item_id: int, order_item: schemas.OrderItemBase, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Actualiza un item de pedido existente de la empresa autenticada.

    Args:
        order_item_id: ID del item de pedido a actualizar
        order_item: Datos a actualizar del item
        company: Empresa autenticada via API key
        db: Sesión de base de datos

    Returns:
        OrderItem: Datos del item de pedido actualizado

    Raises:
        HTTPException 404: Si el item no existe o no pertenece a la empresa
    """
    db_order_item = crud.get_order_item(db, order_item_id=order_item_id)
    if db_order_item is None:
        raise HTTPException(status_code=404, detail="Order item not found")
    db_order = crud.get_order(db, order_id=db_order_item.order_id)
    if db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order item not found")
    return crud.update_order_item(db, order_item_id=order_item_id, order_item_update=order_item)

@router.delete("/{order_item_id}")
def delete_order_item(order_item_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Elimina un item de pedido de la empresa autenticada.

    Args:
        order_item_id: ID del item de pedido a eliminar
        company: Empresa autenticada via API key
        db: Sesión de base de datos

    Returns:
        dict: Mensaje de confirmación

    Raises:
        HTTPException 404: Si el item no existe o no pertenece a la empresa
    """
    db_order_item = crud.get_order_item(db, order_item_id=order_item_id)
    if db_order_item is None:
        raise HTTPException(status_code=404, detail="Order item not found")
    db_order = crud.get_order(db, order_id=db_order_item.order_id)
    if db_order.company_id != company.id:
        raise HTTPException(status_code=404, detail="Order item not found")
    return crud.delete_order_item(db, order_item_id=order_item_id)