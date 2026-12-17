from datetime import datetime
from pydantic import computed_field
from typing import Optional, List
from decimal import Decimal
from sqlmodel import SQLModel, Field, Relationship
from app.modules.categorias.model import Categoria
from app.modules.pedidos.model import DetallePedido

class Producto(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    descripcion: str
    precio_base: float
    imagen_url: str
    stock: int
    disponible: bool
    activo: bool
    categoria_id: int = Field(foreign_key="categoria.id", nullable=False)

    categoria: Optional["Categoria"] = Relationship(back_populates="productos")
    detalles: List["DetallePedido"] = Relationship(back_populates="producto")