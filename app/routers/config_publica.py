from fastapi import APIRouter

from app.schemas.config_publica import ConfigPublicaResponse
from app.services import config_service


router = APIRouter(tags=["Configuración Pública del Sistema"])


@router.get("/config/publica", response_model=ConfigPublicaResponse)
def config_publica() -> ConfigPublicaResponse:
    return config_service.configuracion_publica()
