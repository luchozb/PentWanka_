from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import (
    CodigoMascota,
    CorreoElectronico,
    Dni,
    DistritoResidencia,
    EspecieAnimal,
    NivelEnergia,
    SexoAnimal,
    TelefonoPeru,
)


EspecieFiltro = Literal["Todos", "Perro", "Gato", "Otro"]
EdadFiltro = Literal["Cachorro", "Joven", "Adulto", "Senior"]
TamanoFiltro = Literal["Pequeño", "Mediano", "Grande"]
CategoriaMascota = Literal["Adopción", "Perdido", "Hogar Temporal"]


class MetricasHeroResponse(BaseModel):
    adopciones_realizadas: str
    reencuentros_exitosos: int
    porcentaje_auditado: str


class SaludItem(BaseModel):
    estado: Literal["Al día", "Pendiente", "Programada"]
    detalle: str


class FichaMedica(BaseModel):
    resumen_sanitario: str
    vacuna_sextuple: SaludItem
    vacuna_antirrabica: SaludItem
    esterilizacion: SaludItem
    desparasitacion_integral: SaludItem


class RasgoPersonalidad(BaseModel):
    puntuacion: int = Field(ge=1, le=5)
    descripcion: str


class NivelEnergiaDetalle(BaseModel):
    nivel: NivelEnergia
    descripcion: str


class EducacionDetalle(BaseModel):
    nivel: str
    descripcion: str


class Personalidad(BaseModel):
    con_ninos: RasgoPersonalidad
    con_otros_perros: RasgoPersonalidad
    nivel_energia: NivelEnergiaDetalle
    educacion: EducacionDetalle


class CustodioOficial(BaseModel):
    nombre: str
    direccion: str
    coordinador: str
    cantidad_animales: int
    horario_visitas: str
    latitud: float
    longitud: float
    telefono_whatsapp: str


class EnlacesCompartir(BaseModel):
    url_base: str
    facebook: str
    whatsapp: str
    copiar_link: str


class MascotaResumen(BaseModel):
    codigo_unico: str
    nombre: str
    frase_corta: str
    especie: EspecieAnimal
    raza: str
    edad_texto: str
    edad_categoria: EdadFiltro
    sexo: SexoAnimal
    tamano_y_peso: str
    tamano: TamanoFiltro
    pelaje: str
    microchip: str | None = None
    verificado_wankapets: bool
    distrito: DistritoResidencia
    fecha_ingreso_adopcion: str | None = None
    evaluacion_conductual_superada: bool = False
    categoria: CategoriaMascota
    etiqueta: str
    foto_principal: str
    whatsapp_directo: str


class MascotaDetalle(MascotaResumen):
    galeria_fotos: list[str]
    ficha_medica: FichaMedica
    historia_rescate: str
    personalidad: Personalidad
    custodio_oficial: CustodioOficial
    enlaces_compartir: EnlacesCompartir


class FlujoPaso(BaseModel):
    numero: int
    nombre: str
    estado: str
    detalle: str


class SolicitudAdopcionRequest(BaseModel):
    mascota_id: CodigoMascota
    nombre_completo: str = Field(min_length=3)
    dni: Dni
    telefono_whatsapp: TelefonoPeru
    distrito_residencia: DistritoResidencia
    tipo_vivienda: str = Field(min_length=3)
    tiene_otras_mascotas: bool
    motivo_adopcion: str = Field(min_length=10)
    acepta_visita_pre_evaluacion: Literal[True]
    acepta_seguimiento_6_meses: Literal[True]
    acepta_compromiso_por_vida: Literal[True]


class SolicitudAdopcionResponse(BaseModel):
    codigo_solicitud: str
    estado: str
    pasos: list[FlujoPaso]
    resumen_postulacion: dict[str, str]
    telefono_asistencia_whatsapp: str
    mascota_codigo: str
    mascota_nombre: str
    fecha_registro: datetime


class SolicitudHogarTemporalRequest(BaseModel):
    mascota_id: CodigoMascota | None = None
    tiempo_disponibilidad: str = Field(min_length=3)
    tipo_vivienda_espacio: str = Field(min_length=3)
    nombre_completo: str = Field(min_length=3)
    dni: Dni
    telefono_whatsapp: TelefonoPeru
    distrito_residencia: DistritoResidencia
    correo_electronico: CorreoElectronico | None = None


class SolicitudHogarTemporalResponse(BaseModel):
    codigo_solicitud: str
    confirmacion: Literal["¡Solicitud de hogar temporal Enviada!"]
    pasos: list[FlujoPaso]
    resumen_postulacion: dict[str, str]
    telefono_asistencia_whatsapp: str
    fecha_registro: datetime


class CompartirResponse(BaseModel):
    codigo_unico: str
    plataforma: Literal["facebook", "whatsapp", "copiar_link"]
    url: str
    enlaces: EnlacesCompartir
