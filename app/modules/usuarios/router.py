from fastapi import APIRouter, Depends
from app.core.deps import require_role
from app.modules.usuarios.model import Usuario
from app.modules.usuarios.schemas import UserPublic
from app.modules.usuarios.service import UsuarioService
from app.modules.usuarios.unit_of_work import UsuarioUnitOfWork

router = APIRouter(prefix="/admin/usuarios", tags=["Usuarios (Admin)"])


def get_usuario_service() -> UsuarioService:
    return UsuarioService(UsuarioUnitOfWork())


@router.get("", response_model=list[UserPublic])
def listar_usuarios(
    service: UsuarioService = Depends(get_usuario_service),
    _: Usuario = Depends(require_role(("admin",))),
):
    return service.listar_usuarios()


@router.post("/{id}/activar", response_model=UserPublic)
def activar_usuario(
    id: int,
    service: UsuarioService = Depends(get_usuario_service),
    _: Usuario = Depends(require_role(("admin",))),
):
    return service.activar_usuario(id)


@router.post("/{id}/desactivar", response_model=UserPublic)
def desactivar_usuario(
    id: int,
    service: UsuarioService = Depends(get_usuario_service),
    admin_actual: Usuario = Depends(require_role(("admin",))),
):
    return service.desactivar_usuario(id, admin_actual)