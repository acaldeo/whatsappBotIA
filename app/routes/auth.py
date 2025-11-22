# routes/auth.py - Endpoints para autenticación JWT
# Este archivo maneja el login de usuarios y la generación de tokens JWT

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import timedelta
from ..database import get_db
from .. import crud, schemas
from ..utils.jwt_auth import authenticate_user, create_access_token
from ..settings import JWT_EXPIRATION_HOURS

# Crear el router para los endpoints de autenticación
router = APIRouter()

@router.post("/login", response_model=schemas.Token)
def login_for_access_token(user_credentials: schemas.UserLogin, db: Session = Depends(get_db)):
    """
    Endpoint para login de usuarios y generación de token JWT.

    Recibe credenciales de usuario (username y password) y devuelve un token JWT
    si las credenciales son válidas.

    Args:
        user_credentials (UserLogin): Credenciales del usuario (username, password)
        db (Session): Sesión de base de datos

    Returns:
        Token: Token JWT con tipo "bearer"

    Raises:
        HTTPException 401: Si las credenciales son inválidas
    """
    user = authenticate_user(db, user_credentials.username, user_credentials.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(hours=JWT_EXPIRATION_HOURS)
    access_token = create_access_token(
        data={"user_id": user.id, "username": user.username}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}