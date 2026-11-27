from fastapi import APIRouter, Depends, status

from app.core.security import require_roles
from app.schemas.albergues import AlbergueDetalle, AlbergueResumen, DonacionRequest, DonacionResponse
from app.services import albergues_service


router = APIRouter(prefix="/albergues", tags=["Red de Albergues y Transparencia"])


@router.get("", response_model=list[AlbergueResumen])
def listar_albergues() -> list[AlbergueResumen]:
    return albergues_service.listar_albergues()


@router.post("/donaciones", response_model=DonacionResponse)
def registrar_donacion(
    payload: DonacionRequest,
    usuario=Depends(require_roles("VECINO")),
) -> DonacionResponse:
    return albergues_service.registrar_donacion(payload)


@router.get("/{albergue_id}", response_model=AlbergueDetalle)
def obtener_albergue(albergue_id: str) -> AlbergueDetalle:
    return albergues_service.obtener_albergue(albergue_id)
