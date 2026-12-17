from datetime import datetime, timezone
from sqlalchemy import func
from sqlmodel import Session, select
from app.core.base_repository import BaseRepository
from app.modules.pedidos.model import Pedido


class PedidoRepository(BaseRepository[Pedido]):
    def __init__(self, session: Session):
        super().__init__(session, Pedido)

    def list_paginado(
        self,
        skip: int = 0,
        limit: int = 20,
        usuario_id: int | None = None,
        estado: str | None = None,
    ) -> tuple[int, list[Pedido]]:
        # Consulta base ordenada del pedido más reciente al más antiguo
        statement = select(Pedido)

        # Si se pasa usuario_id (cliente común), filtramos solo sus pedidos (RN-04)
        if usuario_id is not None:
            statement = statement.where(Pedido.usuario_id == usuario_id)

        # Filtro opcional por estado
        if estado is not None:
            statement = statement.where(Pedido.estado == estado)

        # Conteo total antes de aplicar skip y limit
        count_statement = select(func.count()).select_from(statement.subquery())
        total = self.session.exec(count_statement).one()

        # Paginación ordenada por ID descendente
        statement = statement.order_by(Pedido.id.desc()).offset(skip).limit(limit)
        items = list(self.session.exec(statement).all())

        return total, items

    def count_by_estado(self) -> dict[str, int]:
        # Agrupa por estado y cuenta cuántos pedidos hay en cada uno usando func.count
        statement = select(Pedido.estado, func.count(Pedido.id)).group_by(Pedido.estado)
        resultados = self.session.exec(statement).all()
        conteos = {
            "PENDIENTE": 0,
            "EN_PREPARACION": 0,
            "ENTREGADO": 0,
            "CANCELADO": 0,
        }
        for estado, cantidad in resultados:
            if estado in conteos:
                conteos[estado] = cantidad
        return conteos

    def count_pedidos_hoy(self) -> int:
        # Inicio del día actual en UTC (00:00:00)
        inicio_dia = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )
        statement = select(func.count(Pedido.id)).where(Pedido.created_at >= inicio_dia)
        return self.session.exec(statement).one()

    def sum_ingresos_entregados(self) -> float:
        # Suma el campo 'total' únicamente de los pedidos con estado ENTREGADO
        statement = select(func.coalesce(func.sum(Pedido.total), 0.0)).where(
            Pedido.estado == "ENTREGADO"
        )
        return float(self.session.exec(statement).one())