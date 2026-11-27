from fastapi import APIRouter

from app.schemas.impacto import ImpactoResponse, PeriodoImpacto
from app.services import impacto_service


router = APIRouter(prefix="/observatorio", tags=["Observatorio de Impacto y Bienestar Animal"])


@router.get("/impacto", response_model=ImpactoResponse)
def impacto(periodo: PeriodoImpacto = "TODO_2024") -> ImpactoResponse:
    return impacto_service.obtener_impacto(periodo)
