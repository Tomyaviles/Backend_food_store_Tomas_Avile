from app.core.unit_of_work import UnitOfWork
from app.modules.categorias.repository import CategoriaRepository


class CategoriaUnitOfWork(UnitOfWork):
    def __enter__(self):
        # Llama al __enter__ de UnitOfWork para abrir self.session
        super().__enter__()
        # Instancia el repositorio de categorías compartiendo esa misma sesión
        self.categorias = CategoriaRepository(self.session)
        return self