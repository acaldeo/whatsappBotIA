# database.py - Configuración de la base de datos con SQLAlchemy
# Este archivo maneja la conexión a la base de datos, la creación de sesiones
# y proporciona la clase base para los modelos SQLAlchemy.

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# URL de la base de datos SQLite para desarrollo
# sqlite:///./whatsapp_bot.db significa que se creará un archivo whatsapp_bot.db
# en el directorio raíz del proyecto
SQLALCHEMY_DATABASE_URL = "sqlite:///./whatsapp_bot.db"

# Configuración del motor de SQLAlchemy
# create_engine crea el motor de conexión a la base de datos
# connect_args={"check_same_thread": False} es necesario para SQLite en entornos multi-hilo
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)

# Configuración de la sesión de base de datos
# sessionmaker crea una fábrica de sesiones
# autocommit=False: Las transacciones no se confirman automáticamente
# autoflush=False: Los cambios no se envían automáticamente a la base de datos
# bind=engine: Vincula la sesión al motor de la base de datos
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Clase base para todos los modelos SQLAlchemy
# declarative_base() crea una clase base que permite definir modelos como clases Python
Base = declarative_base()

# Dependencia para obtener una sesión de base de datos en los endpoints FastAPI
# Esta función se usa como dependencia en los endpoints para obtener una sesión de DB
# yield db: Proporciona la sesión a la función del endpoint
# finally: db.close(): Cierra la sesión automáticamente después de que el endpoint termine
def get_db():
    """
    Dependencia para obtener una sesión de base de datos.

    Crea una nueva sesión de base de datos, la proporciona al endpoint,
    y la cierra automáticamente al finalizar.

    Yields:
        Session: Sesión de base de datos SQLAlchemy
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
