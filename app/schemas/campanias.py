from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import CorreoElectronico, DistritoResidencia, TelefonoPeru


TipoServicioCampania = Literal[
    "Todas las Campañas",
    "Vacunación y Desparasitación",
    "Esterilización / Castración",
    "Consulta Médica Gratuita",
]
TipoAccionCampania = Literal["AGENDAR_CITA", "VER_DETALLES", "POSTULAR_VOLUNTARIO"]


class CampaniaBase(BaseModel):
    titulo: str = Field(min_length=3)
    fecha: date
    dia_semana: str
    hora_inicio: str
    hora_fin: str
    distrito: DistritoResidencia
    etiquetas: list[str]
    lugar_exacto: str = Field(min_length=3)
    organizador: str = Field(min_length=3)
    costo_texto: str
    requisitos: list[str]
    nota_adicional: str
    tipo_accion: TipoAccionCampania
    tipo_servicio: Literal[
        "Vacunación y Desparasitación",
        "Esterilización / Castración",
        "Consulta Médica Gratuita",
    ]
    brigada: str
    latitud: float
    longitud: float
    cupos_disponibles: int = Field(ge=0)
    periodo: str


class CampaniaResponse(CampaniaBase):
    id: str


class CampaniaCreateRequest(CampaniaBase):
    pass


class CitaRequest(BaseModel):
    campania_id: str = Field(min_length=1)
    nombre_completo: str = Field(min_length=3)
    telefono_whatsapp: TelefonoPeru
    correo_electronico: CorreoElectronico | None = None
    distrito_residencia: DistritoResidencia | None = None
    cantidad_mascotas: int = Field(default=1, ge=1, le=10)


class CitaResponse(BaseModel):
    codigo_cita: str
    confirmacion: Literal["Cita Confirmada"]
    mensaje: str
    campania_id: str
    campania_titulo: str
    lugar_exacto: str
    fecha: date
    hora_inicio: str
    recordatorio_enviado_a: str
    cupos_restantes: int
    fecha_registro: datetime


class VoluntarioRequest(BaseModel):
    campania_id: str = Field(min_length=1)
    nombre_completo: str = Field(min_length=3)
    correo_electronico: CorreoElectronico
    telefono_whatsapp: TelefonoPeru
    perfil: Literal["Estudiante de veterinaria", "Voluntario de sujeción"]
    disponibilidad: str = Field(min_length=3)
    experiencia: str | None = None


class VoluntarioResponse(BaseModel):
    codigo_postulacion: str
    estado: str
    mensaje: str
    campania_id: str
    campania_titulo: str
    perfil: str
    fecha_registro: datetime
