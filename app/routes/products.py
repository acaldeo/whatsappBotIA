from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models
from ..utils.auth import get_current_company

# Crear el router para los endpoints de productos
router = APIRouter()

@router.get("/", response_model=list[schemas.ProductResponse])
def read_products(company: models.Company = Depends(get_current_company), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Lista todos los productos de la empresa autenticada.
    """
    products = crud.get_products(db, company_id=company.id, skip=skip, limit=limit)
    return products

@router.get("/{product_id}", response_model=schemas.ProductResponse)
def read_product(product_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Devuelve un producto específico de la empresa autenticada.
    """
    db_product = crud.get_product(db, product_id)
    if not db_product or db_product.company_id != company.id:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este producto")
    return db_product

@router.post("/", response_model=schemas.ProductResponse)
def create_product(product: schemas.ProductCreate, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Crea un nuevo producto para la empresa autenticada.
    """
    db_product = crud.create_product(db, product, company.id)
    if db_product is None:
        raise HTTPException(status_code=400, detail="Ya existe un producto con ese nombre en la empresa")
    return db_product

@router.put("/{product_id}", response_model=dict)
def update_product(product_id: int, product: schemas.ProductUpdate, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Actualiza un producto existente de la empresa autenticada.
    """
    db_product = crud.update_product(db, product_id, product, company.id)
    if db_product is None:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este producto")
    new_values = product.dict(exclude_unset=True)
    return {
        "message": "Producto actualizado correctamente",
        "id": product_id,
        "new_values": new_values
    }

@router.delete("/{product_id}")
def delete_product(product_id: int, company: models.Company = Depends(get_current_company), db: Session = Depends(get_db)):
    """
    Elimina un producto de la empresa autenticada.
    """
    db_product = crud.delete_product(db, product_id, company.id)
    if db_product is None:
        raise HTTPException(status_code=403, detail="No autorizado para acceder a este producto")
    return {"message": "Producto eliminado correctamente"}