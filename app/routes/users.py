from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas, models
from ..utils.jwt_auth import get_current_user

# Crear el router para los endpoints de usuarios
router = APIRouter()

@router.get("/", response_model=list[schemas.User])
def read_users(current_user: models.User = Depends(get_current_user), skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    """
    Lista todos los usuarios de la empresa del usuario autenticado.

    Args:
        current_user: Usuario autenticado via JWT
        skip: Número de registros a omitir (paginación)
        limit: Número máximo de registros a devolver
        db: Sesión de base de datos

    Returns:
        List[User]: Lista de usuarios de la empresa
    """
    users = crud.get_users(db, company_id=current_user.company_id, skip=skip, limit=limit)
    return users

@router.get("/{user_id}", response_model=schemas.User)
def read_user(user_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Obtiene un usuario específico de la empresa del usuario autenticado.

    Args:
        user_id: ID del usuario a obtener
        current_user: Usuario autenticado via JWT
        db: Sesión de base de datos

    Returns:
        User: Datos del usuario

    Raises:
        HTTPException 404: Si el usuario no existe o no pertenece a la empresa
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None or db_user.company_id != current_user.company_id:
        raise HTTPException(status_code=404, detail="User not found")
    return db_user

@router.post("/", response_model=schemas.User)
def create_user(user: schemas.UserCreate, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Crea un nuevo usuario para la empresa del usuario autenticado.

    Args:
        user: Datos del usuario a crear (incluyendo username y password)
        current_user: Usuario autenticado via JWT
        db: Sesión de base de datos

    Returns:
        User: Datos del usuario creado
    """
    user_data = user.dict()
    user_data['company_id'] = current_user.company_id
    return crud.create_user(db=db, user=user)

@router.put("/{user_id}", response_model=schemas.User)
def update_user(user_id: int, user: schemas.UserBase, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Actualiza un usuario existente de la empresa del usuario autenticado.

    Args:
        user_id: ID del usuario a actualizar
        user: Datos a actualizar del usuario
        current_user: Usuario autenticado via JWT
        db: Sesión de base de datos

    Returns:
        User: Datos del usuario actualizado

    Raises:
        HTTPException 404: Si el usuario no existe o no pertenece a la empresa
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None or db_user.company_id != current_user.company_id:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.update_user(db, user_id=user_id, user_update=user)

@router.delete("/{user_id}")
def delete_user(user_id: int, current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Elimina un usuario de la empresa del usuario autenticado.

    Args:
        user_id: ID del usuario a eliminar
        current_user: Usuario autenticado via JWT
        db: Sesión de base de datos

    Returns:
        dict: Mensaje de confirmación

    Raises:
        HTTPException 404: Si el usuario no existe o no pertenece a la empresa
    """
    db_user = crud.get_user(db, user_id=user_id)
    if db_user is None or db_user.company_id != current_user.company_id:
        raise HTTPException(status_code=404, detail="User not found")
    return crud.delete_user(db, user_id=user_id)