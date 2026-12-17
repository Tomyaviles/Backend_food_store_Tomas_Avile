from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime, timezone

if TYPE_CHECKING:
    from app.modules.pedidos.model import Pedido




class Usuario(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    username:str
    full_name: str
    email: str
    hashed_password: str
    role: str
    disabled: bool
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc), nullable=False
    )


    pedidos: list["Pedido"] = Relationship(back_populates="usuario")