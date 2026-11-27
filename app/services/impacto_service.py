from fastapi import HTTPException, status

from app.repositories.memory_store import store
from app.schemas.impacto import ImpactoResponse


def obtener_impacto(periodo: str) -> ImpactoResponse:
    datos = store.datos_impacto()
    if periodo not in datos["periodos"]:
        raise HTTPException(status_code=400, detail="Periodo no soportado")
    return ImpactoResponse.model_validate(
        {
            "periodo": periodo,
            "kpis": datos["periodos"][periodo],
            "trazabilidad_distritos": datos["distritos"],
            "muro_transparencia": datos["finales_felices"],
        }
    )
