from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

from app.schemas.common import CorreoElectronico


class InfraestructuraItem(BaseModel):
    area: str
    titulo: str
    descripcion: str
    foto: str


class NecesidadItem(BaseModel):
    categoria: Literal["Alimento Balanceado", "Medicinas Veterinarias", "Abrigo & Limpieza"]
    urgencia: Literal["Crítica", "Alta", "Media"]
    detalle: str


class PuntoAcopio(BaseModel):
    direccion: str
    horarios: str
    contacto: str


class BalanceMensual(BaseModel):
    periodo: str
    ingresos_soles: float
    gastos_soles: float
    saldo_soles: float
    moneda: str = "PEN"
    garantia: str = "Garantía WankaPets"
    auditado_por: str
    actualizado_en: str


class AlbergueResumen(BaseModel):
    id: str
    nombre: str
    distrito: str
    direccion: str
    estado_alerta: Literal["Nivel Crítico", "Alerta Médica", "Espacio Disponible"]
    animales_actuales: int
    capacidad_maxima: int
    porcentaje_ocupacion: int
    foto_principal: str
    telefono_whatsapp: str


class AlbergueDetalle(AlbergueResumen):
    ruc_registro: str
    coordinadora: str
    anio_fundacion: int
    mision: str
    cupos_reservados_emergencias: int
    infraestructura: list[InfraestructuraItem]
    necesidades_del_mes: list[NecesidadItem]
    puntos_acopio: list[PuntoAcopio]
    latitud: float
    longitud: float
    horario_visitas: str
    horario_voluntariado: str
    balance_mensual_auditado: BalanceMensual


class DonacionRequest(BaseModel):
    albergue_id: str = Field(min_length=1)
    nombre_donante: str | None = None
    correo_electronico: CorreoElectronico | None = None
    monto: float = Field(gt=0)
    metodo: Literal["Yape", "Plin"]
    mensaje: str | None = None


class DonacionResponse(BaseModel):
    codigo_donacion: str
    estado: str
    mensaje: str
    albergue_id: str
    albergue_nombre: str
    monto: float
    metodo: Literal["Yape", "Plin"]
    referencia_pago: str
    balance_mensual_actualizado: BalanceMensual
    garantia_wankapets: str
    fecha_registro: datetime
