from pydantic import computed_field
from typing import Optional, List
from decimal import Decimal
from datetime import datetime, timezone
from sqlmodel import SQLModel, Field, Relationship




class Pedido(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    usuario_id: int = Field(foreign_key="usuario.id", nullable=False)
    estado: str
    forma_pago: str
    direccion_entrega: str
    notas: str
    total: float
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False
    )
    updated_at: datetime = Field(
    default_factory=lambda: datetime.now(timezone.utc),
    nullable=False,
)

    usuario: "Usuario" = Relationship(back_populates="pedidos")    
    items: list["DetallePedido"] = Relationship(back_populates="pedido")


class DetallePedido(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    pedido_id: Optional[int] = Field(default=None, foreign_key="pedido.id") 
    producto_id: int = Field(foreign_key="producto.id", nullable=False)
    cantidad: int
    nombre_producto: str
    precio_unitario: float
    subtotal: float
    
    producto:Optional["Producto"] = Relationship(back_populates="detalles")
    pedido: Optional["Pedido"] = Relationship(back_populates="items")
        