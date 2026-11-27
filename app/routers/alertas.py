from datetime import datetime

from fastapi import APIRouter, File, Form, UploadFile

from app.core.config import settings
from app.schemas.alertas import (
    AlertaResponse,
    EnlaceGrupoResponse,
    ReporteAlertaData,
    VistaPreviaResponse,
)
from app.schemas.common import CodigoExpediente, DistritoAlerta, EspecieAnimal, SexoAnimal, TamanoReporte
from app.services import alertas_service
from fastapi.responses import FileResponse


router = APIRouter(prefix="/alertas", tags=["Red de Alerta Rápida"])


@router.post("/vista-previa", response_model=VistaPreviaResponse)
def vista_previa(payload: ReporteAlertaData) -> VistaPreviaResponse:
    return alertas_service.vista_previa(payload)


@router.post("", response_model=AlertaResponse, status_code=201)
async def publicar_alerta(
    motivo_reporte: str = Form(...),
    especie: EspecieAnimal = Form(...),
    nombre_animal: str = Form(...),
    raza_o_tipo: str = Form(...),
    sexo: SexoAnimal = Form(...),
    tamano: TamanoReporte = Form(...),
    senas_particulares: str = Form(...),
    distrito: DistritoAlerta = Form(...),
    referencia_cruce_calles: str = Form(...),
    fecha_hora_aproximada: datetime = Form(...),
    latitud: float = Form(...),
    longitud: float = Form(...),
    radio_busqueda_km: float = Form(2.0),
    nombre_contacto: str = Form(...),
    telefono_whatsapp: str = Form(...),
    correo_electronico: str = Form(...),
    mantener_numero_visible: bool = Form(...),
    acepta_difusion_comunitaria: bool = Form(...),
    fotografia: UploadFile = File(...),
) -> AlertaResponse:
    payload = ReporteAlertaData.model_validate(
        {
            "motivo_reporte": motivo_reporte,
            "especie": especie,
            "nombre_animal": nombre_animal,
            "raza_o_tipo": raza_o_tipo,
            "sexo": sexo,
            "tamano": tamano,
            "senas_particulares": senas_particulares,
            "distrito": distrito,
            "referencia_cruce_calles": referencia_cruce_calles,
            "fecha_hora_aproximada": fecha_hora_aproximada,
            "latitud": latitud,
            "longitud": longitud,
            "radio_busqueda_km": radio_busqueda_km,
            "nombre_contacto": nombre_contacto,
            "telefono_whatsapp": telefono_whatsapp,
            "correo_electronico": correo_electronico,
            "mantener_numero_visible": mantener_numero_visible,
            "acepta_difusion_comunitaria": acepta_difusion_comunitaria,
        }
    )
    contenido = await fotografia.read()
    return alertas_service.publicar(payload, contenido, fotografia.filename or "")


@router.get("", response_model=list[AlertaResponse])
def listar_alertas() -> list[AlertaResponse]:
    return alertas_service.listar_alertas()


@router.get("/{codigo}", response_model=AlertaResponse)
def obtener_alerta(codigo: CodigoExpediente) -> AlertaResponse:
    return alertas_service.obtener_alerta(codigo)


@router.get("/{codigo}/afiche")
def descargar_afiche(codigo: CodigoExpediente) -> FileResponse:
    informacion = alertas_service.descargar_afiche(codigo)
    ruta = settings.UPLOAD_DIR / informacion.nombre_archivo
    return FileResponse(ruta, media_type="image/png", filename=informacion.nombre_archivo)


@router.get("/{codigo}/enlace-grupos", response_model=EnlaceGrupoResponse)
def enlace_grupos(codigo: CodigoExpediente) -> EnlaceGrupoResponse:
    return alertas_service.enlace_grupos(codigo)
