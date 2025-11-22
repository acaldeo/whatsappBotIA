# utils/jwt_auth.py - Utilidades para autenticación JWT
# Este archivo maneja la generación y validación de tokens JWT
# Incluye funciones para hashing de contraseñas y verificación de tokens

import jwt
from datetime import datetime, timedelta
from typing import Optional
from passlib.context import CryptContext
from fastapi import HTTPException, status, Depends, Header
from sqlalchemy.orm import Session
from .. import crud, models
from ..database import get_db
from ..settings import JWT_SECRET_KEY, JWT_ALGORITHM, JWT_EXPIRATION_HOURS

def get_token_from_header(authorization: str = Header(...)):
    """
    Extraer el token JWT del header Authorization.

    Args:
        authorization (str): Header Authorization en formato "Bearer <token>"

    Returns:
        str: Token JWT

    Raises:
        HTTPException 401: Si el header no tiene el formato correcto
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authorization header format"
        )
    return authorization.split(" ")[1]

# Configuración para hashing de contraseñas
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Verificar si una contraseña en texto plano coincide con el hash.

    Args:
        plain_password (str): Contraseña en texto plano
        hashed_password (str): Hash de la contraseña almacenada

    Returns:
        bool: True si coinciden, False en caso contrario
    """
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    """
    Generar hash de una contraseña.

    Args:
        password (str): Contraseña en texto plano

    Returns:
        str: Hash de la contraseña
    """
    return pwd_context.hash(password)

def authenticate_user(db, username: str, password: str):
    """
    Autenticar un usuario con username y password.

    Args:
        db: Sesión de base de datos
        username (str): Nombre de usuario
        password (str): Contraseña en texto plano

    Returns:
        models.User: Usuario autenticado si las credenciales son válidas, None en caso contrario
    """
    user = crud.get_user_by_username(db, username)
    if not user:
        return None
    if not verify_password(password, user.password_hash):
        return None
    return user

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """
    Crear un token de acceso JWT.

    Args:
        data (dict): Datos a incluir en el payload del token
        expires_delta (Optional[timedelta]): Tiempo de expiración del token

    Returns:
        str: Token JWT codificado
    """
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)
    return encoded_jwt

def verify_token(token: str):
    """
    Verificar y decodificar un token JWT.

    Args:
        token (str): Token JWT a verificar

    Returns:
        dict: Payload del token si es válido

    Raises:
        HTTPException: Si el token es inválido o ha expirado
    """
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id: int = payload.get("user_id")
        username: str = payload.get("username")
        if user_id is None or username is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token payload"
            )
        return {"user_id": user_id, "username": username}
    except jwt.ExpiredSignatureError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token has expired"
        )
    except jwt.JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid token"
        )

def get_current_user(token: str = Depends(get_token_from_header), db: Session = Depends(get_db)):
    """
    Dependencia para obtener el usuario actual autenticado desde el token JWT.

    Esta función se usa como dependencia en los endpoints que requieren autenticación JWT.
    Extrae el token del header, lo verifica y retorna el usuario correspondiente.

    Args:
        token (str): Token JWT del header (inyectado por FastAPI)
        db (Session): Sesión de base de datos (inyectada por FastAPI)

    Returns:
        models.User: Usuario autenticado

    Raises:
        HTTPException 401: Si el token es inválido o ha expirado
    """
    token_data = verify_token(token)
    user = crud.get_user(db, user_id=token_data["user_id"])
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )
    return user