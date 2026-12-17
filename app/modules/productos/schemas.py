from sqlmodel import SQLModel, Field
from app.modules.categorias.schemas import CategoriaRead


# Schema para crear un producto (POST /productos)
class ProductoCreate(SQLModel):
    categoria_id: int
    nombre: str = Field(min_length=2, max_length=150)
    descripcion: str | None = None
    precio_base: float = Field(ge=0)  # Debe ser mayor o igual a 0
    imagen_url: str | None = None
    stock: int = Field(default=0, ge=0)  # Debe ser mayor o igual a 0
    disponible: bool = True


# Schema para actualización parcial (PUT /productos/{id})
class ProductoUpdate(SQLModel):
    categoria_id: int | None = None
    nombre: str | None = Field(default=None, min_length=2, max_length=150)
    descripcion: str | None = None
    precio_base: float | None = Field(default=None, ge=0)
    imagen_url: str | None = None
    stock: int | None = Field(default=None, ge=0)
    disponible: bool | None = None


# Schema específico para actualizar stock y disponibilidad (PATCH /productos/{id}/stock)
class ProductoStockUpdate(SQLModel):
    stock: int = Field(ge=0)
    disponible: bool


# Schema de salida de un producto, incluye la relación anidada 'categoria'
class ProductoRead(SQLModel):
    id: int
    categoria_id: int
    nombre: str
    descripcion: str | None
    precio_base: float
    imagen_url: str | None
    stock: int
    disponible: bool
    activo: bool
    categoria: CategoriaRead


# Schema de salida paginada exigido por la especificación
class ProductosPaginados(SQLModel):
    total: int
    items: list[ProductoRead]