# routes/companies.py - Endpoints para la gestión de empresas
# Este archivo define los endpoints REST para crear, leer, actualizar y eliminar empresas

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models

# Crear el router para los endpoints de empresas
router = APIRouter()

@router.get("/", response_model=list[schemas.CompanyResponse])
def read_companies(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    companies = crud.get_companies(db, skip=skip, limit=limit)
    return companies

@router.get("/{company_id}", response_model=schemas.CompanyResponse)
def read_company(company_id: int, db: Session = Depends(get_db)):
    db_company = crud.get_company(db, company_id=company_id)
    if db_company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return db_company

@router.post("/", response_model=schemas.CompanyResponse)
def create_company(company: schemas.CompanyCreate, db: Session = Depends(get_db)):
    return crud.create_company(db=db, company=company)

@router.put("/{company_id}", response_model=schemas.CompanyResponse)
def update_company(company_id: int, company: schemas.CompanyUpdate, db: Session = Depends(get_db)):
    db_company = crud.update_company(db, company_id=company_id, company_update=company)
    if db_company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return db_company

@router.delete("/{company_id}")
def delete_company(company_id: int, db: Session = Depends(get_db)):
    db_company = crud.delete_company(db, company_id=company_id)
    if db_company is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return {"message": "Company deleted"}

@router.put("/{company_id}/deposit-config", response_model=schemas.CompanyDepositConfigResponse)
def update_deposit_config(company_id: int, config: schemas.CompanyDepositConfig, db: Session = Depends(get_db)):
    """
    Actualizar la configuración de seña de una empresa.

    Args:
        company_id (int): ID de la empresa
        config (CompanyDepositConfig): Configuración de seña
        db (Session): Sesión de base de datos

    Returns:
        CompanyDepositConfigResponse: Configuración actualizada

    Raises:
        HTTPException 404: Si la empresa no existe
        HTTPException 400: Si la configuración es inválida
    """
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Validar configuración
    if config.require_deposit:
        if config.deposit_percentage is None:
            raise HTTPException(status_code=400, detail="Debe indicar un porcentaje de seña")
        if not (0 <= config.deposit_percentage <= 100):
            raise HTTPException(status_code=400, detail="El porcentaje debe estar entre 0 y 100")
        if config.deposit_alias is None:
            raise HTTPException(status_code=400, detail="Debe indicar un alias de depósito")

    company.require_deposit = config.require_deposit
    if not config.require_deposit:
        company.deposit_percentage = 0.0
        company.deposit_alias = None
    else:
        company.deposit_percentage = config.deposit_percentage
        company.deposit_alias = config.deposit_alias

    db.commit()
    db.refresh(company)
    return schemas.CompanyDepositConfigResponse(
        company_id=company.id,
        require_deposit=company.require_deposit,
        deposit_percentage=company.deposit_percentage,
        deposit_alias=company.deposit_alias,
        message="Configuración de seña actualizada"
    )

@router.put("/{company_id}/reminder-config", response_model=schemas.CompanyReminderConfigResponse)
def update_reminder_config(company_id: int, config: schemas.CompanyReminderConfig, db: Session = Depends(get_db)):
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    if config.reminder_interval_days < 1:
        raise HTTPException(status_code=400, detail="El intervalo de días debe ser al menos 1")

    company.auto_reminders_enabled = config.auto_reminders_enabled
    company.reminder_interval_days = config.reminder_interval_days

    db.commit()
    db.refresh(company)
    return schemas.CompanyReminderConfigResponse(
        company_id=company.id,
        auto_reminders_enabled=company.auto_reminders_enabled,
        reminder_interval_days=company.reminder_interval_days,
        message="Configuración de recordatorios actualizada"
    )

@router.put("/{company_id}/response-message", response_model=schemas.CompanyResponseMessageResponse)
def update_response_message(company_id: int, config: schemas.CompanyResponseMessage, db: Session = Depends(get_db)):
    company = db.query(models.Company).filter(models.Company.id == company_id).first()
    if not company:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    company.response_message = config.response_message

    db.commit()
    db.refresh(company)
    return schemas.CompanyResponseMessageResponse(
        company_id=company.id,
        response_message=company.response_message,
        message="Mensaje de respuesta actualizado correctamente"
    )