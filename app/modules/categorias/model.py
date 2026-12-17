from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import datetime


class Categoria(SQLModel, table=True):

    __tablename__ = "categoria"

    id: Optional[int] = Field(default=None, primary_key=True)
    nombre: str
    descripcion: str
    activo: bool

    productos: List["Producto"] = Relationship(back_populates="categoria")