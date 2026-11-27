from typing import Literal

from pydantic import BaseModel


PeriodoImpacto = Literal["TODO_2024", "ULTIMO_TRIMESTRE", "ESTE_MES"]
EstadoFinalFeliz = Literal["Adoptado", "En Paso Final", "Familia Reunida"]
EtiquetaAuditoria = Literal["100% Auditado", "Subvencionado", "Campaña Subvencionada"]


class KpiItem(BaseModel):
    valor: str
    detalle: str


class DistribucionDistrito(BaseModel):
    distrito: str
    porcentaje: int
    conteo: int


class FinalFeliz(BaseModel):
    id: str
    nombre_mascota: str
    foto_antes: str
    foto_despues: str
    historia: str
    estado: EstadoFinalFeliz
    costo_medico: str
    etiqueta_auditoria: EtiquetaAuditoria
    distrito: str
    fecha: str


class ImpactoResponse(BaseModel):
    periodo: PeriodoImpacto
    kpis: dict[str, KpiItem]
    trazabilidad_distritos: list[DistribucionDistrito]
    muro_transparencia: list[FinalFeliz]
