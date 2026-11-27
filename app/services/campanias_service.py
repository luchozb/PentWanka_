from datetime import datetime, timezone

from fastapi import HTTPException, status

from app.repositories.memory_store import store
from app.schemas.campanias import (
    CampaniaCreateRequest,
    CampaniaResponse,
    CitaRequest,
    CitaResponse,
    VoluntarioRequest,
    VoluntarioResponse,
)


def listar_campanias(
    busqueda: str | None = None,
    distrito: str | None = None,
    periodo: str | None = None,
    tipo_servicio: str | None = None,
) -> list[CampaniaResponse]:
    campanias = store.listar_campanias()
    texto = busqueda.strip().lower() if busqueda else ""
    filtros = [
        lambda c: not texto or any(texto in str(c[campo]).lower() for campo in ("lugar_exacto", "brigada", "organizador")),
        lambda c: not distrito or c["distrito"] == distrito,
        lambda c: not periodo or c["periodo"] == periodo,
        lambda c: not tipo_servicio
        or tipo_servicio == "Todas las Campañas"
        or c["tipo_servicio"] == tipo_servicio,
    ]
    return [CampaniaResponse.model_validate(c) for c in campanias if all(filtro(c) for filtro in filtros)]


def obtener_campania(campania_id: str) -> CampaniaResponse:
    campania = store.campania_por_id(campania_id)
    if not campania:
        raise HTTPException(status_code=404, detail="Campaña no encontrada")
    return CampaniaResponse.model_validate(campania)


def agendar_cita(payload: CitaRequest) -> CitaResponse:
    campania = store.campania_por_id(payload.campania_id)
    if not campania:
        raise HTTPException(status_code=404, detail="Campaña no encontrada")
    if campania["tipo_accion"] != "AGENDAR_CITA":
        raise HTTPException(status_code=400, detail="Esta campaña no permite agendar cita; usa la acción indicada")
    if campania["cupos_disponibles"] < payload.cantidad_mascotas:
        raise HTTPException(status_code=409, detail="No hay cupos disponibles para la cantidad solicitada")
    codigo = store.next_code("CITA")
    respuesta = CitaResponse(
        codigo_cita=codigo,
        confirmacion="Cita Confirmada",
        mensaje="Cita Confirmada enviamos el recordatorio a tu número",
        campania_id=campania["id"],
        campania_titulo=campania["titulo"],
        lugar_exacto=campania["lugar_exacto"],
        fecha=campania["fecha"],
        hora_inicio=campania["hora_inicio"],
        recordatorio_enviado_a=payload.telefono_whatsapp,
        cupos_restantes=campania["cupos_disponibles"] - payload.cantidad_mascotas,
        fecha_registro=datetime.now(timezone.utc),
    )
    store.registrar_cita(
        {
            **respuesta.model_dump(mode="json"),
            "cantidad_mascotas": payload.cantidad_mascotas,
            "solicitante": payload.model_dump(mode="json"),
        }
    )
    return respuesta


def postular_voluntario(payload: VoluntarioRequest) -> VoluntarioResponse:
    campania = store.campania_por_id(payload.campania_id)
    if not campania:
        raise HTTPException(status_code=404, detail="Campaña no encontrada")
    if campania["tipo_accion"] != "POSTULAR_VOLUNTARIO":
        raise HTTPException(status_code=400, detail="Esta campaña no permite postulación de voluntariado")
    codigo = store.next_code("VOL")
    respuesta = VoluntarioResponse(
        codigo_postulacion=codigo,
        estado="Postulación recibida",
        mensaje="Postulación registrada. El coordinador de la brigada te contactará por WhatsApp.",
        campania_id=campania["id"],
        campania_titulo=campania["titulo"],
        perfil=payload.perfil,
        fecha_registro=datetime.now(timezone.utc),
    )
    store.registrar_voluntario(
        {
            **respuesta.model_dump(mode="json"),
            "postulante": payload.model_dump(mode="json"),
        }
    )
    return respuesta


def registrar_campania(payload: CampaniaCreateRequest) -> CampaniaResponse:
    campania = {"id": store.next_code("CAM"), **payload.model_dump(mode="json")}
    store.guardar_campania(campania)
    return CampaniaResponse.model_validate(campania)
