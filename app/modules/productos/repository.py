from sqlalchemy import func
from sqlmodel import Session, select
from app.core.base_repository import BaseRepository
from app.modules.productos.model import Producto


class ProductoRepository(BaseRepository[Producto]):
    def __init__(self, session: Session):
        super().__init__(session, Producto)

    def get_active_by_id(self, producto_id: int) -> Producto | None:
        # Obtiene un producto solo si existe y está activo (activo == True)
        statement = select(Producto).where(
            Producto.id == producto_id,
            Producto.activo == True,  # noqa: E712
        )
        return self.session.exec(statement).first()

    def search(
        self,
        skip: int = 0,
        limit: int = 20,
        search: str | None = None,
        categoria_id: int | None = None,
        disponible: bool | None = None,
    ) -> tuple[int, list[Producto]]:
        # 1. Construimos la consulta base filtrando siempre por productos activos
        statement = select(Producto).where(Producto.activo == True)  # noqa: E712

        # 2. Aplicamos filtros dinámicos si fueron enviados en los query params
        if search:
            # ilike busca coincidencia parcial ignorando mayúsculas y minúsculas
            statement = statement.where(Producto.nombre.ilike(f"%{search}%"))
        if categoria_id is not None:
            statement = statement.where(Producto.categoria_id == categoria_id)
        if disponible is not None:
            statement = statement.where(Producto.disponible == disponible)

        # 3. Calculamos el total de registros que cumplen los filtros (antes de paginar)
        count_statement = select(func.count()).select_from(statement.subquery())
        total = self.session.exec(count_statement).one()

        # 4. Aplicamos ordenamiento y paginación (offset / limit)
        statement = statement.order_by(Producto.id).offset(skip).limit(limit)
        items = list(self.session.exec(statement).all())

        return total, items