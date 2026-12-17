from datetime import datetime
from typing import Literal
from sqlmodel import SQLModel, Field

# Tipos literales para validar valores permitidos automáticamente en Pydantic/SQLModel (RN-06 y estados)
FormaPagoLiteral = Literal["EFECTIVO", "TRANSFERENCIA"]
EstadoPedidoLiteral = Literal["PENDIENTE", "EN_PREPARACION", "ENTREGADO", "CANCELADO"]


# Cada línea que envía el cliente desde su carrito al confirmar la compra
class ItemPedidoCreate(SQLModel):
    producto_id: int
    cantidad: int = Field(ge=1)  # Mínimo 1 unidad por línea


# Cuerpo de POST /pedidos (RN-01 y RN-06)
class PedidoCreate(SQLModel):
    items: list[ItemPedidoCreate] = Field(min_length=1)  # Mínimo 1 ítem en el pedido
    forma_pago: FormaPagoLiteral
    direccion_entrega: str = Field(min_length=5, max_length=200)
    notas: str | None = None


# Schema de salida de cada línea del pedido (incluye los datos históricos copiados)
class DetallePedidoRead(SQLModel):
    producto_id: int
    nombre_producto: str
    precio_unitario: float
    cantidad: int
    subtotal: float


# Schema de salida completo de un pedido con sus líneas anidadas
class PedidoRead(SQLModel):
    id: int
    usuario_id: int
    estado: str
    forma_pago: str
    direccion_entrega: str
    notas: str | None
    total: float
    created_at: datetime
    updated_at: datetime | None = None
    items: list[DetallePedidoRead]


# Schema de salida paginada para GET /pedidos
class PedidosPaginados(SQLModel):
    total: int
    items: list[PedidoRead]


# Cuerpo para PATCH /pedidos/{id}/estado (usado por el admin)
class CambioEstado(SQLModel):
    estado: EstadoPedidoLiteral


# Schema de salida para GET /pedidos/resumen (tarjetas del dashboard de admin)
class ResumenPedidos(SQLModel):
    pendientes: int
    en_preparacion: int
    entregados: int
    cancelados: int
    pedidos_hoy: int
    ingresos_entregados: float