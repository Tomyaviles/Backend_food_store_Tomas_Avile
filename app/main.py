from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.core.config import settings
from app.db.database import create_all_table

# Importamos todos los modelos para asegurarnos de que SQLModel los registre al crear tablas
from app.modules.usuarios.model import Usuario  # noqa: F401
from app.modules.categorias.model import Categoria  # noqa: F401
from app.modules.productos.model import Producto  # noqa: F401
from app.modules.pedidos.model import Pedido, DetallePedido  # noqa: F401

# Importamos los routers de cada módulo de dominio
from app.modules.auth.router import router as auth_router
from app.modules.usuarios.router import router as usuarios_router
from app.modules.categorias.router import router as categorias_router
from app.modules.productos.router import router as productos_router
from app.modules.pedidos.router import router as pedidos_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Al iniciar la aplicación, crea las tablas en la base de datos si aún no existen
    create_all_table()
    yield

origins = [
    settings.FRONTEND_ORIGIN,
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app = FastAPI(
    title="Food Store API",
    description="API REST para sistema de pedidos de comida - TPI Programación 4 (UTN)",
    version="1.0.0",
    lifespan=lifespan,
)

# Configuración de CORS: allow_credentials=True es obligatorio para cookies HttpOnly
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Registramos todos los routers bajo el prefijo /api/v1
API_PREFIX = "/api/v1"
app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(usuarios_router, prefix=API_PREFIX)
app.include_router(categorias_router, prefix=API_PREFIX)
app.include_router(productos_router, prefix=API_PREFIX)
app.include_router(pedidos_router, prefix=API_PREFIX)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "docs": "/docs"}