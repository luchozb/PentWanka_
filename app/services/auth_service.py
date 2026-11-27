from datetime import datetime, timezone
import secrets

from fastapi import HTTPException, status

from app.core.config import settings
from app.core.security import create_access_token, hash_password, verify_password
from app.repositories.memory_store import store
from app.schemas.auth import (
    GoogleRequest,
    LoginRequest,
    RecuperacionPasswordRequest,
    RecuperacionPasswordResponse,
    RegistroAlbergue,
    RegistroRequest,
    RegistroResponse,
    RegistroVeterinaria,
    RegistroVecino,
    ReniecResponse,
    TokenResponse,
    UsuarioResponse,
)


_NOMBRES_RENIEC = (
    "Rosa María Huamán Ccama",
    "Carlos Alberto Quispe Rojas",
    "Lucía Fernanda Palomino Vargas",
    "Jorge Luis Ccanto Lázaro",
    "Ana Cecilia Balbín Torres",
)
_DISTRITOS_RENIEC = ("El Tambo", "Chilca", "Huancayo Centro", "Pilcomayo", "San Jerónimo")


def _token_para(usuario: dict, recordar_sesion: bool = False) -> str:
    return create_access_token(
        {"sub": usuario["correo_electronico"], "rol": usuario["rol"]},
        recordar_sesion=recordar_sesion,
    )


def _nuevo_id() -> str:
    return f"USR-{len(store.usuarios) + 1:03d}"


def registrar(payload: RegistroRequest) -> RegistroResponse:
    if isinstance(payload, RegistroVecino):
        correo = payload.correo_electronico
        nombre = payload.nombre_completo
        telefono = payload.telefono_whatsapp
        datos = {
            "dni": payload.dni,
            "distrito_residencia": payload.distrito_residencia,
            "acepto_compromiso_etico": payload.acepto_compromiso_etico,
        }
        rol = "VECINO"
    elif isinstance(payload, RegistroAlbergue):
        correo = payload.correo_institucional
        nombre = payload.nombre_albergue
        telefono = payload.telefono_institucional_yape_plin
        datos = {
            "ruc_o_registro_comunal": payload.ruc_o_registro_comunal,
            "representante_legal": payload.representante_legal,
            "capacidad_maxima_animales": payload.capacidad_maxima_animales,
            "ubicacion_direccion": payload.ubicacion_direccion,
        }
        rol = "ALBERGUE"
    else:
        correo = payload.correo_director_medico
        nombre = payload.razon_social
        telefono = payload.telefono_emergencias
        datos = {
            "numero_colegiatura_cmvp": payload.numero_colegiatura_cmvp,
            "direccion_fisica": payload.direccion_fisica,
            "servicios_disponibles": payload.servicios_disponibles,
        }
        rol = "VETERINARIA"

    correo = correo.strip().lower()
    if store.obtener_usuario_por_correo(correo):
        raise HTTPException(status_code=400, detail="El correo electrónico ya está registrado")

    usuario = {
        "id": _nuevo_id(),
        "rol": rol,
        "nombre_completo": nombre,
        "correo_electronico": correo,
        "password_hash": hash_password(payload.password),
        "telefono_whatsapp": telefono,
        "registrado_con_google": False,
        "creado_en": datetime.now(timezone.utc).isoformat(),
        **datos,
    }
    store.guardar_usuario(usuario)
    return RegistroResponse(
        mensaje=f"Registro cívico {rol} completado correctamente",
        usuario=UsuarioResponse.model_validate(usuario),
        access_token=_token_para(usuario),
    )


def login(payload: LoginRequest) -> TokenResponse:
    usuario = store.obtener_usuario_por_correo(payload.correo_electronico)
    if not usuario or not verify_password(payload.password, usuario["password_hash"]):
        raise HTTPException(status_code=401, detail="Correo electrónico o contraseña incorrectos")
    return TokenResponse(
        access_token=_token_para(usuario, payload.recordar_sesion),
        expires_in=(
            settings.REMEMBER_TOKEN_EXPIRE_MINUTES
            if payload.recordar_sesion
            else settings.ACCESS_TOKEN_EXPIRE_MINUTES
        ),
        rol=usuario["rol"],
        nombre=usuario["nombre_completo"],
        recordar_sesion=payload.recordar_sesion,
    )


def continuar_con_google(payload: GoogleRequest) -> TokenResponse:
    correo = payload.correo_electronico.strip().lower()
    usuario = store.obtener_usuario_por_correo(correo)
    if not usuario:
        usuario = {
            "id": _nuevo_id(),
            "rol": "VECINO",
            "nombre_completo": payload.nombre_completo,
            "correo_electronico": correo,
            "password_hash": hash_password(secrets.token_urlsafe(18)),
            "telefono_whatsapp": None,
            "registrado_con_google": True,
            "creado_en": datetime.now(timezone.utc).isoformat(),
        }
        store.guardar_usuario(usuario)
    return TokenResponse(
        access_token=_token_para(usuario),
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES,
        rol=usuario["rol"],
        nombre=usuario["nombre_completo"],
        recordar_sesion=False,
    )


def recuperar_password(payload: RecuperacionPasswordRequest) -> RecuperacionPasswordResponse:
    correo = payload.correo_electronico.strip().lower()
    if not store.obtener_usuario_por_correo(correo):
        raise HTTPException(status_code=404, detail="No existe una cuenta con ese correo electrónico")
    return RecuperacionPasswordResponse(
        mensaje="Se envió un enlace de recuperación simulado a tu correo electrónico",
        codigo_referencia=store.next_code("REC"),
        expira_en_minutos=30,
    )


def validar_reniec(dni: str) -> ReniecResponse:
    indice = int(dni) % len(_NOMBRES_RENIEC)
    return ReniecResponse(
        dni=dni,
        valido=True,
        nombre_completo=_NOMBRES_RENIEC[indice],
        distrito=_DISTRITOS_RENIEC[indice],
        mensaje="Validación RENIEC simulada: DNI válido y coincide con el registro civil",
    )
