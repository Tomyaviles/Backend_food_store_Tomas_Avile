from app.modules.categorias.model import Categoria
from app.modules.categorias.schemas import CategoriaCreate, CategoriaUpdate, CategoriaRead
from app.modules.categorias.unit_of_work import CategoriaUnitOfWork


# Excepciones de dominio propias del módulo (el Router las traducirá a HTTP 404 y 409)
class CategoriaNoEncontrada(Exception):
    pass


class NombreDuplicado(Exception):
    pass


class CategoriaService:
    def __init__(self, uow: CategoriaUnitOfWork):
        self.uow = uow

    def listar_activas(self) -> list[CategoriaRead]:
        # Abrimos la unidad de trabajo
        with self.uow as uow:
            categorias = uow.categorias.list_activas()
            # Convertimos los modelos de tabla a schemas de lectura dentro del bloque with
            return [CategoriaRead.model_validate(c) for c in categorias]

    def obtener_por_id(self, categoria_id: int) -> CategoriaRead:
        with self.uow as uow:
            # Si no existe o tiene activo=False, se considera inexistente
            categoria = uow.categorias.get_active_by_id(categoria_id)
            if not categoria:
                raise CategoriaNoEncontrada("Categoría no encontrada")
            return CategoriaRead.model_validate(categoria)

    def crear(self, data: CategoriaCreate) -> CategoriaRead:
        with self.uow as uow:
            # Validamos que el nombre no esté repetido
            if uow.categorias.get_by_nombre(data.nombre):
                raise NombreDuplicado(f"Ya existe una categoría con el nombre '{data.nombre}'")

            nueva = Categoria(
                nombre=data.nombre,
                descripcion=data.descripcion,
                activo=True,
            )
            # add() hace flush() y refresh() para obtener el ID generado sin hacer commit aún
            uow.categorias.add(nueva)
            # Al salir del bloque 'with', UnitOfWork hará commit automáticamente
            return CategoriaRead.model_validate(nueva)

    def actualizar(self, categoria_id: int, data: CategoriaUpdate) -> CategoriaRead:
        with self.uow as uow:
            categoria = uow.categorias.get_active_by_id(categoria_id)
            if not categoria:
                raise CategoriaNoEncontrada("Categoría no encontrada")

            # Si se quiere cambiar el nombre y es distinto al actual, verificamos duplicados
            if data.nombre is not None and data.nombre != categoria.nombre:
                if uow.categorias.get_by_nombre(data.nombre):
                    raise NombreDuplicado(f"Ya existe una categoría con el nombre '{data.nombre}'")

            # Actualización parcial: exclude_unset=True extrae solo los campos enviados en el JSON
            datos_actualizados = data.model_dump(exclude_unset=True)
            for campo, valor in datos_actualizados.items():
                setattr(categoria, campo, valor)

            uow.session.add(categoria)
            uow.session.flush()
            uow.session.refresh(categoria)
            return CategoriaRead.model_validate(categoria)

    def eliminar_logico(self, categoria_id: int) -> None:
        with self.uow as uow:
            categoria = uow.categorias.get_active_by_id(categoria_id)
            if not categoria:
                raise CategoriaNoEncontrada("Categoría no encontrada")

            # Baja lógica: no borramos el registro de la BD, solo marcamos activo = False
            categoria.activo = False
            uow.session.add(categoria)