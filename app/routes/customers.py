from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models
from ..utils.auth import get_current_company

# Crear el router para los endpoints de clientes
router = APIRouter()

@router.get("/", response_model=list[schemas.Customer])
def read_customers(
    company: models.Company = Depends(get_current_company),
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """
    Lista todos los clientes de la empresa.

    - **X-API-Key**: Header requerido para autenticación
    - **skip**: Número de registros a omitir (paginación)
    - **limit**: Número máximo de registros a devolver (paginación)

    Returns:
        List[Customer]: Lista de clientes de la empresa
    """
    customers = crud.get_customers(db, company_id=company.id, skip=skip, limit=limit)
    return customers

@router.get("/{customer_id}", response_model=schemas.Customer)
def read_customer(
    customer_id: int,
    company: models.Company = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    """
    Obtiene los datos de un cliente específico.

    - **customer_id**: ID del cliente a obtener
    - **X-API-Key**: Header requerido para autenticación

    Returns:
        Customer: Datos del cliente

    Raises:
        HTTPException 403: Si no autorizado para acceder a este cliente
    """
    db_customer = crud.get_customer(db, customer_id=customer_id)
    if db_customer is None or db_customer.company_id != company.id:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este cliente")
    return db_customer

@router.post("/", response_model=schemas.Customer)
def create_customer(
    customer: schemas.CustomerCreate,
    company: models.Company = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    """
    Crea un nuevo cliente.

    - **customer**: Datos del cliente a crear
    - **X-API-Key**: Header requerido para autenticación

    Returns:
        Customer: Datos del cliente creado

    Raises:
        HTTPException 400: Si el cliente ya existe (mismo phone_number)
        HTTPException 401: Si la API key es inválida
    """
    db_customer = crud.create_customer(db=db, customer=customer, company_id=company.id)

    if db_customer is None:
        raise HTTPException(status_code=400, detail="El cliente ya existe")

    return db_customer

@router.put("/{customer_id}", response_model=dict)
def update_customer(
    customer_id: int,
    customer: schemas.CustomerUpdate,
    company: models.Company = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    """
    Actualiza un cliente existente.

    - **customer_id**: ID del cliente a actualizar
    - **customer**: Datos a actualizar del cliente
    - **X-API-Key**: Header requerido para autenticación

    Returns:
        dict: Mensaje de confirmación y valores actualizados

    Raises:
        HTTPException 403: Si no autorizado para acceder a este cliente
        HTTPException 400: Si el phone_number ya existe en otro cliente
        HTTPException 401: Si la API key es inválida
    """
    # Check if customer exists and belongs to company
    db_customer = crud.get_customer(db, customer_id=customer_id)
    if db_customer is None or db_customer.company_id != company.id:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este cliente")

    # Attempt to update
    updated_customer = crud.update_customer(db, customer_id=customer_id, customer_update=customer, company_id=company.id)

    if updated_customer is None:
        # This means phone number duplicate
        raise HTTPException(status_code=400, detail="Phone number already exists in another customer")

    # Get the new values
    new_values = {k: v for k, v in customer.dict(exclude_unset=True).items() if v is not None}

    return {
        "message": "Cliente actualizado correctamente",
        "id": updated_customer.id,
        "new_values": new_values
    }

@router.delete("/{customer_id}", response_model=dict)
def delete_customer(
    customer_id: int,
    company: models.Company = Depends(get_current_company),
    db: Session = Depends(get_db)
):
    """
    Elimina un cliente.

    - **customer_id**: ID del cliente a eliminar
    - **X-API-Key**: Header requerido para autenticación

    Returns:
        dict: Mensaje de confirmación

    Raises:
        HTTPException 403: Si no autorizado para acceder a este cliente
        HTTPException 401: Si la API key es inválida
    """
    db_customer = crud.get_customer(db, customer_id=customer_id)
    if db_customer is None or db_customer.company_id != company.id:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este cliente")

    crud.delete_customer(db, customer_id=customer_id, company_id=company.id)

    return {"message": "Cliente eliminado correctamente"}