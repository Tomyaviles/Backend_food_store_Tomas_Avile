from sqlmodel import SQLModel, Field


# Schema de entrada para crear una categoría (POST /categorias)
class CategoriaCreate(SQLModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: str | None = None


# Schema de entrada para actualizar parcialmente una categoría (PUT /categorias/{id})
# Todos los campos son opcionales porque PUT hace actualización parcial según consigna
class CategoriaUpdate(SQLModel):
    nombre: str | None = Field(default=None, min_length=2, max_length=100)
    descripcion: str | None = None


# Schema de salida para devolver una categoría al cliente
class CategoriaRead(SQLModel):
    id: int
    nombre: str
    descripcion: str | None
    activo: bool