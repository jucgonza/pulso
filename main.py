from fastapi import FastAPI

from contextlib import asynccontextmanager

# Endpoints API
from api.v1.router import router as api_router
# Vistas html
from views.router import router as views_router

# Conexión a base de datos
from core.database import create_db_and_tables


# Ciclo de vida de la app
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    yield


# Intancia de la app
app = FastAPI(lifespan=lifespan)

# Rutas
app.include_router(api_router, prefix="/api/v1")
app.include_router(views_router, prefix="")