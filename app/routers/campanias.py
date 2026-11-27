from fastapi import APIRouter, Depends, HTTPException, status

from app.core.security import require_roles
from app.schemas.campanias import (
    CampaniaCreateRequest,
    CampaniaResponse,
    CitaRequest,
    CitaResponse,
    TipoServicioCampania,
    VoluntarioRequest,
    VoluntarioResponse,
)
from app.schemas.common import DistritoResidencia
from app.services import campanias_service


router = APIRouter(prefix="/campanias", tags=["Campañas Veterinarias y Jornadas Sanitarias"])


@router.get("", response_model=list[CampaniaResponse])
def listar_campanias(
    busqueda: str | None = None,
    distrito: DistritoResidencia | None = None,
    periodo: str | None = None,
    tipo_servicio: TipoServicioCampania | None = None,
) -> list[CampaniaResponse]:
    return campanias_service.listar_campanias(busqueda, distrito, periodo, tipo_servicio)


@router.post("/registrar", response_model=CampaniaResponse, status_code=status.HTTP_201_CREATED)
def registrar_campania(
    payload: CampaniaCreateRequest,
    usuario=Depends(require_roles("ALBERGUE", "VETERINARIA")),
) -> CampaniaResponse:
    return campanias_service.registrar_campania(payload)


@router.get("/{campania_id}", response_model=CampaniaResponse)
def obtener_campania(campania_id: str) -> CampaniaResponse:
    return campanias_service.obtener_campania(campania_id)


@router.post("/{campania_id}/citas", response_model=CitaResponse)
def agendar_cita(
    campania_id: str,
    payload: CitaRequest,
    usuario=Depends(require_roles("VECINO")),
) -> CitaResponse:
    if campania_id.strip().upper() != payload.campania_id.strip().upper():
        raise HTTPException(status_code=400, detail="El identificador de campaña no coincide con el cuerpo")
    return campanias_service.agendar_cita(payload)


@router.post("/{campania_id}/voluntarios", response_model=VoluntarioResponse)
def postular_voluntario(
    campania_id: str,
    payload: VoluntarioRequest,
    usuario=Depends(require_roles("VECINO")),
) -> VoluntarioResponse:
    if campania_id.strip().upper() != payload.campania_id.strip().upper():
        raise HTTPException(status_code=400, detail="El identificador de campaña no coincide con el cuerpo")
    return campanias_service.postular_voluntario(payload)
