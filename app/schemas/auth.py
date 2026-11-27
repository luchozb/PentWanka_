from datetime import datetime
from typing import Annotated, Literal, Union

from pydantic import BaseModel, Field

from app.schemas.common import CorreoElectronico, Dni, DistritoResidencia, Password, TelefonoPeru


RolUsuario = Literal["VECINO", "ALBERGUE", "VETERINARIA"]
ServicioVeterinario = Literal[
    "Esterilización",
    "Vacunación / Desparasit.",
    "Cirugías & Rayos X",
    "Internamiento 24h",
    "Triage Callejero",
    "Ecografía Canina",
]
SERVICIOS_VETERINARIOS: tuple[str, ...] = (
    "Esterilización",
    "Vacunación / Desparasit.",
    "Cirugías & Rayos X",
    "Internamiento 24h",
    "Triage Callejero",
    "Ecografía Canina",
)


class RegistroVecino(BaseModel):
    rol: Literal["VECINO"] = "VECINO"
    nombre_completo: str = Field(min_length=3)
    dni: Dni
    telefono_whatsapp: TelefonoPeru
    distrito_residencia: DistritoResidencia
    correo_electronico: CorreoElectronico
    password: Password
    acepto_compromiso_etico: Literal[True]


class RegistroAlbergue(BaseModel):
    rol: Literal["ALBERGUE"] = "ALBERGUE"
    nombre_albergue: str = Field(min_length=3)
    ruc_o_registro_comunal: str = Field(min_length=4)
    representante_legal: str = Field(min_length=3)
    capacidad_maxima_animales: int = Field(gt=0)
    ubicacion_direccion: str = Field(min_length=5)
    telefono_institucional_yape_plin: TelefonoPeru
    correo_institucional: CorreoElectronico
    password: Password


class RegistroVeterinaria(BaseModel):
    rol: Literal["VETERINARIA"] = "VETERINARIA"
    razon_social: str = Field(min_length=3)
    numero_colegiatura_cmvp: str = Field(min_length=1)
    direccion_fisica: str = Field(min_length=5)
    telefono_emergencias: TelefonoPeru
    servicios_disponibles: list[ServicioVeterinario] = Field(min_length=1)
    correo_director_medico: CorreoElectronico
    password: Password


RegistroRequest = Annotated[
    Union[RegistroVecino, RegistroAlbergue, RegistroVeterinaria],
    Field(discriminator="rol"),
]


class LoginRequest(BaseModel):
    correo_electronico: CorreoElectronico
    password: str = Field(min_length=1)
    recordar_sesion: bool = False


class GoogleRequest(BaseModel):
    correo_electronico: CorreoElectronico
    nombre_completo: str = Field(min_length=3)


class RecuperacionPasswordRequest(BaseModel):
    correo_electronico: CorreoElectronico


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int
    rol: RolUsuario
    nombre: str
    recordar_sesion: bool


class UsuarioResponse(BaseModel):
    id: str
    rol: RolUsuario
    nombre_completo: str
    correo_electronico: str
    telefono_whatsapp: str | None = None
    distrito_residencia: DistritoResidencia | None = None
    dni: str | None = None
    registrado_con_google: bool = False
    creado_en: datetime


class ReniecResponse(BaseModel):
    dni: str
    valido: bool
    nombre_completo: str
    distrito: DistritoResidencia
    mensaje: str


class RecuperacionPasswordResponse(BaseModel):
    mensaje: str
    codigo_referencia: str
    expira_en_minutos: int


class RegistroResponse(BaseModel):
    mensaje: str
    usuario: UsuarioResponse
    access_token: str
    token_type: Literal["bearer"] = "bearer"
