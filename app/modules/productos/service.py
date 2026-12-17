from app.modules.productos.model import Producto
from app.modules.productos.schemas import (
    ProductoCreate,
    ProductoUpdate,
    ProductoStockUpdate,
    ProductoRead,
    ProductosPaginados,
)
from app.modules.productos.unit_of_work import ProductoUnitOfWork
from app.modules.categorias.service import CategoriaNoEncontrada


# Excepción de dominio propia del módulo
class ProductoNoEncontrado(Exception):
    pass


class ProductoService:
    def __init__(self, uow: ProductoUnitOfWork):
        self.uow = uow

    def listar_paginado(
        self,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        categoria_id: int | None = None,
        disponible: bool | None = None,
    ) -> ProductosPaginados:
        with self.uow as uow:
            total, productos = uow.productos.search(
                skip=skip,
                limit=limit,
                search=search,
                categoria_id=categoria_id,
                disponible=disponible,
            )
            # Al validar ProductoRead dentro del bloque with, SQLModel carga automáticamente
            # la relación producto.categoria porque la sesión sigue abierta
            items_read = [ProductoRead.model_validate(p) for p in productos]
            return ProductosPaginados(total=total, items=items_read)

    def obtener_por_id(self, producto_id: int) -> ProductoRead:
        with self.uow as uow:
            producto = uow.productos.get_active_by_id(producto_id)
            if not producto:
                raise ProductoNoEncontrado("Producto no encontrado")
            return ProductoRead.model_validate(producto)

    def crear(self, data: ProductoCreate) -> ProductoRead:
        with self.uow as uow:
            # Verificamos que la categoría exista y esté activa (si no, 404 según tabla)
            categoria = uow.categorias.get_active_by_id(data.categoria_id)
            if not categoria:
                raise CategoriaNoEncontrada("La categoría especificada no existe o está inactiva")

            nuevo = Producto(
                categoria_id=data.categoria_id,
                nombre=data.nombre,
                descripcion=data.descripcion,
                precio_base=data.precio_base,
                imagen_url=data.imagen_url,
                stock=data.stock,
                disponible=data.disponible,
                activo=True,
            )
            uow.productos.add(nuevo)
            return ProductoRead.model_validate(nuevo)

    def actualizar(self, producto_id: int, data: ProductoUpdate) -> ProductoRead:
        with self.uow as uow:
            producto = uow.productos.get_active_by_id(producto_id)
            if not producto:
                raise ProductoNoEncontrado("Producto no encontrado")

            # Si se envía una nueva categoria_id, validamos que exista y esté activa
            if data.categoria_id is not None:
                categoria = uow.categorias.get_active_by_id(data.categoria_id)
                if not categoria:
                    raise CategoriaNoEncontrada("La categoría especificada no existe o está inactiva")

            # Actualización parcial: solo modificamos los campos enviados
            datos_actualizados = data.model_dump(exclude_unset=True)
            for campo, valor in datos_actualizados.items():
                setattr(producto, campo, valor)

            uow.session.add(producto)
            uow.session.flush()
            uow.session.refresh(producto)
            return ProductoRead.model_validate(producto)

    def actualizar_stock(self, producto_id: int, data: ProductoStockUpdate) -> ProductoRead:
        with self.uow as uow:
            producto = uow.productos.get_active_by_id(producto_id)
            if not producto:
                raise ProductoNoEncontrado("Producto no encontrado")

            producto.stock = data.stock
            producto.disponible = data.disponible

            uow.session.add(producto)
            uow.session.flush()
            uow.session.refresh(producto)
            return ProductoRead.model_validate(producto)

    def eliminar_logico(self, producto_id: int) -> None:
        with self.uow as uow:
            producto = uow.productos.get_active_by_id(producto_id)
            if not producto:
                raise ProductoNoEncontrado("Producto no encontrado")

            # Baja lógica: marcamos activo = False
            producto.activo = False
            uow.session.add(producto)