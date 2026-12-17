from fastapi import HTTPException, status
from app.modules.usuarios.model import Usuario
from app.modules.usuarios.schemas import UserPublic
from app.modules.usuarios.unit_of_work import UsuarioUnitOfWork


class UsuarioService:
    def __init__(self, uow: UsuarioUnitOfWork):
        self.uow = uow

    def listar_usuarios(self) -> list[UserPublic]:
        with self.uow as uow:
            usuarios = uow.usuarios.list_all()
            return [UserPublic.model_validate(u) for u in usuarios]

    def activar_usuario(self, user_id: int) -> UserPublic:
        with self.uow as uow:
            usuario = uow.usuarios.get_by_id(user_id)
            if not usuario:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuario no encontrado",
                )
            usuario.disabled = False
            uow.session.add(usuario)
            return UserPublic.model_validate(usuario)

    def desactivar_usuario(self, user_id: int, admin_actual: Usuario) -> UserPublic:
        if user_id == admin_actual.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No puedes desactivar tu propia cuenta de administrador",
            )
        with self.uow as uow:
            usuario = uow.usuarios.get_by_id(user_id)
            if not usuario:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Usuario no encontrado",
                )
            usuario.disabled = True
            uow.session.add(usuario)
            return UserPublic.model_validate(usuario)