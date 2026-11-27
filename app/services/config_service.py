from app.repositories.memory_store import store
from app.schemas.config_publica import ConfigPublicaResponse


def configuracion_publica() -> ConfigPublicaResponse:
    return ConfigPublicaResponse.model_validate(store.datos_config_publica())
