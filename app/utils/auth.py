# utils/auth.py - Sistema de autenticación para el bot multi-empresa
# Este archivo maneja la autenticación usando API keys para identificar empresas
# y proporcionar acceso seguro a los endpoints

from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, models

def get_api_key(api_key: str = Header(..., alias="X-API-Key")):
    """
    Obtener la API key del header de la request.

    Args:
        api_key (str): Clave API enviada en el header X-API-Key de la request

    Returns:
        str: La API key extraída
    """
    return api_key

def verify_company(api_key: str, db: Session):
    """
    Verificar que la API key corresponde a una empresa válida.

    Args:
        api_key (str): Clave API a verificar
        db (Session): Sesión de base de datos

    Returns:
        models.Company: Objeto de la empresa si la API key es válida

    Raises:
        HTTPException: Si la API key no es válida (401 Unauthorized)
    """
    company = crud.get_company_by_api_key(db, api_key)
    if not company:
        raise HTTPException(status_code=401, detail="Invalid API key")
    return company

def get_current_company(api_key: str = Depends(get_api_key), db: Session = Depends(get_db)):
    """
    Dependencia para obtener la empresa actual autenticada.

    Esta función se usa como dependencia en los endpoints que requieren autenticación.
    Automáticamente verifica la API key y retorna la empresa correspondiente.

    Args:
        api_key (str): Clave API del header (inyectada por FastAPI)
        db (Session): Sesión de base de datos (inyectada por FastAPI)

    Returns:
        models.Company: Empresa autenticada
    """
    return verify_company(api_key, db)