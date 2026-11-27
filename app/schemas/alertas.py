from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import (
    CodigoExpediente,
    CorreoElectronico,
    DistritoAlerta,
    EspecieAnimal,
    SexoAnimal,
    TamanoReporte,
    TelefonoPeru,
)


MotivoReporte = Literal["PERDIDA", "HALLAZGO", "HOGAR_TEMPORAL"]


class ReporteAlertaData(BaseModel):
    motivo_reporte: MotivoReporte
    especie: EspecieAnimal
    nombre_animal: str = Field(min_length=1)
    raza_o_tipo: str = Field(min_length=1)
    sexo: SexoAnimal
    tamano: TamanoReporte
    senas_particulares: str = Field(min_length=3)
    distrito: DistritoAlerta
    referencia_cruce_calles: str = Field(min_length=3)
    fecha_hora_aproximada: datetime
    latitud: float = Field(ge=-90, le=90)
    longitud: float = Field(ge=-180, le=180)
    radio_busqueda_km: float = Field(default=2.0, gt=0, le=100)
    nombre_contacto: str = Field(min_length=3)
    telefono_whatsapp: TelefonoPeru
    correo_electronico: CorreoElectronico
    mantener_numero_visible: bool
    acepta_difusion_comunitaria: bool


class AlertaResponse(ReporteAlertaData):
    codigo_expediente: str
    codigo_afiche: str
    etiqueta: str
    banner_afiche: str
    estado: Literal["Activa", "Atendida"]
    foto_url: str
    afiche_url: str
    qr_url: str
    enlace_difusion_whatsapp: str
    notificacion: str
    veterinarias_notificadas: int
    brigadas_notificadas: int
    creado_en: datetime


class VistaPreviaResponse(BaseModel):
    etiqueta: str
    banner_afiche: str
    titulo_afiche: str
    texto_afiche: str
    distrito: DistritoAlerta
    radio_busqueda_km: float
    listo_para_publicar: bool


class DescargaAficheResponse(BaseModel):
    codigo_expediente: str
    codigo_afiche: str
    nombre_archivo: str
    url_descarga: str
    url_qr: str


class EnlaceGrupoResponse(BaseModel):
    codigo_expediente: str
    enlace_difusion_whatsapp: str
    mensaje: str
    url_expediente: str
