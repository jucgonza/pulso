from sqlmodel import Session, SQLModel, create_engine
from core.config import settings

# Conexión a Base de datos SQLite
sqlite_url = f"sqlite:///{settings.database_url}"

connect_args = {"check_same_thread": False}
engine = create_engine(sqlite_url, connect_args=connect_args)


def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# Dependencia para inyectar la sesión en los endpoints
def get_session():
    with Session(engine) as session:
        yield session