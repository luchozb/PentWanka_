from datetime import datetime, timedelta, timezone
from typing import Callable

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings
from app.repositories.memory_store import store
from app.schemas.auth import RolUsuario, UsuarioResponse


_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")


def hash_password(password: str) -> str:
    return _pwd_context.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    return _pwd_context.verify(password, password_hash)


def create_access_token(data: dict, recordar_sesion: bool = False) -> str:
    payload = dict(data)
    minutos = settings.REMEMBER_TOKEN_EXPIRE_MINUTES if recordar_sesion else settings.ACCESS_TOKEN_EXPIRE_MINUTES
    payload.update(
        {
            "sub": str(payload.get("sub", "")),
            "rol": payload.get("rol"),
            "exp": datetime.now(timezone.utc) + timedelta(minutes=minutos),
        }
    )
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_access_token(token: str) -> dict:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token de autenticación inválido o expirado",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not payload.get("sub"):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token sin identificación de usuario",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return payload


async def get_current_user(token: str = Depends(oauth2_scheme)) -> UsuarioResponse:
    payload = decode_access_token(token)
    usuario = store.obtener_usuario_por_correo(str(payload["sub"]))
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado o inactivo",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return UsuarioResponse.model_validate(usuario)


def require_roles(*roles: RolUsuario) -> Callable:
    async def dependency(usuario: UsuarioResponse = Depends(get_current_user)) -> UsuarioResponse:
        if usuario.rol not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Rol no autorizado. Se requiere uno de: {', '.join(roles)}",
            )
        return usuario

    return dependency


def minutos_expiracion(recordar_sesion: bool) -> int:
    return settings.REMEMBER_TOKEN_EXPIRE_MINUTES if recordar_sesion else settings.ACCESS_TOKEN_EXPIRE_MINUTES
