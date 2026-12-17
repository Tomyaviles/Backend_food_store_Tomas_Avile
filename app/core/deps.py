from fastapi import Cookie, Depends, HTTPException, status
from sqlmodel import select
from app.db.database import session_factory
from app.core.security import decode_access_token
from app.modules.usuarios.model import Usuario



def get_current_user(access_token: str | None = Cookie(default=None)) -> Usuario:

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No autneticado o sesion invalida"
    )

    if not access_token:
        raise credentials_exception

    payload = decode_access_token(access_token)
    if payload is None:
        raise credentials_exception

    username: str | None = payload.get("sub")
    if username is None:
        raise credentials_exception


    with session_factory() as session:
        statament = select(Usuario).where(Usuario.username == username)
        user = session.exec(statament).first()

        if user is None:
            raise credentials_exception
        return user


def get_current_active_user(
        current_user: Usuario = Depends(get_current_user)
) -> Usuario:
    if current_user.disabled: 
        raise HTTPException(
            status_code = status.HTTP_400_BAD_REQUEST,
            detail="Cuenta de usuario desactivada"
        )
    return current_user



def require_role(allowed_roles: tuple[str, ...] | list[str]):
    def role_checker(
            current_user: Usuario = Depends(get_current_active_user),
    ) -> Usuario:
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tiene permisos suficientes para realizar esta accion"
            )
        return current_user
    return role_checker