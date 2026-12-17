from sqlmodel import Session, select
from app.core.base_repository import BaseRepository
from app.modules.categorias.model import Categoria


class CategoriaRepository(BaseRepository[Categoria]):
    def __init__(self, session: Session):
        # Inicializa el repositorio base indicando que su modelo es Categoria
        super().__init__(session, Categoria)

    def get_by_nombre(self, nombre: str) -> Categoria | None:
        # Busca por nombre exacto (sin filtrar por activo, ya que la baja lógica no libera el nombre único)
        statement = select(Categoria).where(Categoria.nombre == nombre)
        return self.session.exec(statement).first()

    def get_active_by_id(self, categoria_id: int) -> Categoria | None:
        # Devuelve la categoría solo si existe y está activa (activo == True)
        statement = select(Categoria).where(
            Categoria.id == categoria_id,
            Categoria.activo == True,  # noqa: E712
        )
        return self.session.exec(statement).first()

    def list_activas(self) -> list[Categoria]:
        # Lista todas las categorías activas ordenadas por ID
        statement = (
            select(Categoria)
            .where(Categoria.activo == True)  # noqa: E712
            .order_by(Categoria.id)
        )
        return list(self.session.exec(statement).all())