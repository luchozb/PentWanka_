from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import require_roles
from app.schemas.common import CodigoMascota, DistritoResidencia
from app.schemas.mascotas import (
    CompartirResponse,
    EdadFiltro,
    EspecieFiltro,
    MascotaDetalle,
    MascotaResumen,
    MetricasHeroResponse,
    SolicitudAdopcionRequest,
    SolicitudAdopcionResponse,
    SolicitudHogarTemporalRequest,
    SolicitudHogarTemporalResponse,
    TamanoFiltro,
)
from app.services import mascotas_service


router = APIRouter(prefix="/mascotas", tags=["Inicio y Catálogo de Mascotas"])


@router.get("/metricas-hero", response_model=MetricasHeroResponse)
def metricas_hero() -> MetricasHeroResponse:
    return mascotas_service.metricas_hero()


@router.get("/reportes-perdidos", response_model=list[MascotaResumen])
def reportes_perdidos() -> list[MascotaResumen]:
    return mascotas_service.listar_mascotas(categoria="Perdido")


@router.get("/hogares-temporales", response_model=list[MascotaResumen])
def hogares_temporales() -> list[MascotaResumen]:
    return mascotas_service.listar_mascotas(categoria="Hogar Temporal")


@router.get("/catalogo", response_model=list[MascotaResumen])
def catalogo(
    especie: EspecieFiltro = "Todos",
    edad: EdadFiltro | None = None,
    tamano: TamanoFiltro | None = None,
    distrito: DistritoResidencia | None = None,
) -> list[MascotaResumen]:
    return mascotas_service.listar_mascotas(
        categoria="Adopción",
        especie=especie,
        edad=edad,
        tamano=tamano,
        distrito=distrito,
    )


@router.post("/solicitudes/hogar-temporal", response_model=SolicitudHogarTemporalResponse)
def solicitar_hogar_temporal(
    payload: SolicitudHogarTemporalRequest,
    usuario=Depends(require_roles("VECINO")),
) -> SolicitudHogarTemporalResponse:
    return mascotas_service.solicitar_hogar_temporal(payload)


@router.get("/{codigo}", response_model=MascotaDetalle)
def detalle(codigo: CodigoMascota) -> MascotaDetalle:
    return mascotas_service.detalle_mascota(codigo)


@router.post("/{codigo}/solicitar-adopcion", response_model=SolicitudAdopcionResponse)
def solicitar_adopcion(
    codigo: CodigoMascota,
    payload: SolicitudAdopcionRequest,
    usuario=Depends(require_roles("VECINO")),
) -> SolicitudAdopcionResponse:
    if codigo.strip().upper() != payload.mascota_id.strip().upper():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="El código de la mascota no coincide con el cuerpo")
    return mascotas_service.solicitar_adopcion(payload)


@router.get("/{codigo}/compartir", response_model=CompartirResponse)
def compartir(
    codigo: CodigoMascota,
    plataforma: Literal["facebook", "whatsapp", "copiar_link"],
) -> CompartirResponse:
    return mascotas_service.compartir(codigo, plataforma)
