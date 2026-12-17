
# MANEJO DE FECHA PARA LA EXPIRACION DE TOKENS
from datetime import datetime, timedelta, timezone

#Libreria para JWT
from jose import JWTError, jwt

from passlib.context import CryptContext

#Configuracion central (SECRET_KEY, ALGORITHM, expiracion, etc) 
from app.core.config import settings



#HASHING DE CONTRASEÑAS




pdw_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(plain: str) -> str:

    """
    Recibe una contraseña en texto plano y devuelve su hash bcrypt


    Importante:

    - bcrypt incluye salto automatico
    - cada hash generado para el mismo input es distinto
    """

    return pdw_context.hash(plain)


def verify_password(plain: str, hashed:str) -> bool:

    """
    Verifica si una password en texto plano coincide con un hash

    Internamente
    - Extrae el salt del hash
    - Recalcula el hash
    - COmprada de forma segura (timing-attack safe)
    """
    return pdw_context.verify(plain, hashed)




# JWT (JSON Web Token)


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:

    """
    Genera un JWT firmado (HS256)
    """


    to_encode = data.copy()


    # Define expiracion:
    # - usa un valor custom si viene
    # - sino usa config global
    expire = datetime.now(timezone.utc) + (
        expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )


    #Agrega claims al payload
    to_encode.update({
        "type" : "access", # distingue el access token de un futuro refresh token 
        "exp" : expire
    })


    # Firma el token:
    #- SECRET_KEY 
    # - ALGORITHM - HS256

    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str)-> dict | None:

    """
    Decodificay valida un JWT

    Validaciones implicitas de jwt.decode
    - Firma valida
    - Algoritmo permitido
    - Expiracion (exp)

    Validacion adicional
    - type == access (evita usar refresh token como access)

    Retorna:
    - dict - payload valido
    - None - token invalido(cualquier error)


    Nota de diseño
    - se encapsulan excepciones -> el caller no maneja errores criptograficos

    """


    try:
        # Decodifica y valida firma + exp

        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        # Rechaza tokens que no sean de acceso
        if payload.get("type") != "access":
            return None
        return payload

    except JWTError:
        # CUalquier problema (firma, expiracion, formato, etc)
        return None