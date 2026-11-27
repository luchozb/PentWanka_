from datetime import datetime, timezone
from urllib.parse import quote

from fastapi import HTTPException, status

from app.repositories.memory_store import store
from app.schemas.common import url_publica
from app.schemas.mascotas import (
    CompartirResponse,
    EnlacesCompartir,
    FlujoPaso,
    MascotaDetalle,
    MascotaResumen,
    MetricasHeroResponse,
    SolicitudAdopcionRequest,
    SolicitudAdopcionResponse,
    SolicitudHogarTemporalRequest,
    SolicitudHogarTemporalResponse,
)


def metricas_hero() -> MetricasHeroResponse:
    return MetricasHeroResponse(
        adopciones_realizadas="418+",
        reencuentros_exitosos=12,
        porcentaje_auditado="100%",
    )


def _telefono_whatsapp(telefono: str, mensaje: str) -> str:
    return f"https://wa.me/{telefono.replace('+', '')}?text={quote(mensaje, safe='')}"


def _enlaces(codigo: str, nombre: str) -> EnlacesCompartir:
    url = url_publica(f"/api/mascotas/{quote(codigo, safe='')}")
    mensaje = f"Conoce a {nombre} y ayuda a encontrarle un hogar responsable: {url}"
    return EnlacesCompartir(
        url_base=url,
        facebook=f"https://www.facebook.com/sharer/sharer.php?u={quote(url, safe='')}",
        whatsapp=f"https://wa.me/?text={quote(mensaje, safe='')}",
        copiar_link=url,
    )


def _resumen(mascota: dict) -> MascotaResumen:
    telefono = mascota["custodio_oficial"]["telefono_whatsapp"]
    mensaje = f"Hola, me interesa {mascota['nombre']} ({mascota['codigo_unico']}) de WankaPets Huancayo"
    return MascotaResumen.model_validate(
        {**mascota, "whatsapp_directo": _telefono_whatsapp(telefono, mensaje)}
    )


def listar_mascotas(
    categoria: str | None = None,
    especie: str | None = None,
    edad: str | None = None,
    tamano: str | None = None,
    distrito: str | None = None,
) -> list[MascotaResumen]:
    mascotas = store.listar_mascotas()
    filtros = [
        lambda m: categoria is None or m["categoria"] == categoria,
        lambda m: especie in (None, "Todos") or m["especie"] == especie,
        lambda m: edad is None or m["edad_categoria"] == edad,
        lambda m: tamano is None or m["tamano"] == tamano,
        lambda m: distrito is None or m["distrito"] == distrito,
    ]
    return [_resumen(m) for m in mascotas if all(filtro(m) for filtro in filtros)]


def detalle_mascota(codigo: str) -> MascotaDetalle:
    mascota = store.mascota_por_codigo(codigo)
    if not mascota:
        raise HTTPException(status_code=404, detail="Mascota no encontrada")
    telefono = mascota["custodio_oficial"]["telefono_whatsapp"]
    mensaje = f"Hola, me interesa {mascota['nombre']} ({mascota['codigo_unico']}) de WankaPets Huancayo"
    return MascotaDetalle.model_validate(
        {
            **mascota,
            "whatsapp_directo": _telefono_whatsapp(telefono, mensaje),
            "enlaces_compartir": _enlaces(mascota["codigo_unico"], mascota["nombre"]),
        }
    )


def _pasos_tracker() -> list[FlujoPaso]:
    return [
        FlujoPaso(
            numero=1,
            nombre="Revisión del Albergue",
            estado="En revisión",
            detalle="24-48h",
        ),
        FlujoPaso(
            numero=2,
            nombre="Contacto WhatsApp",
            estado="Pendiente",
            detalle="El refugio coordinará una conversación contigo",
        ),
        FlujoPaso(
            numero=3,
            nombre="Firma y Entrega",
            estado="Pendiente",
            detalle="Firma del compromiso y entrega responsable",
        ),
    ]


def solicitar_adopcion(payload: SolicitudAdopcionRequest) -> SolicitudAdopcionResponse:
    mascota = store.mascota_por_codigo(payload.mascota_id)
    if not mascota:
        raise HTTPException(status_code=404, detail="La mascota indicada no existe")
    codigo = store.next_code("SOL")
    telefono_refugio = mascota["custodio_oficial"]["telefono_whatsapp"]
    respuesta = SolicitudAdopcionResponse(
        codigo_solicitud=codigo,
        estado="Paso 1: Revisión del Albergue [En revisión, 24-48h]",
        pasos=_pasos_tracker(),
        resumen_postulacion={
            "nombre_completo": payload.nombre_completo,
            "dni": payload.dni,
            "telefono_whatsapp": payload.telefono_whatsapp,
            "distrito_residencia": payload.distrito_residencia,
            "tipo_vivienda": payload.tipo_vivienda,
            "tiene_otras_mascotas": "Sí" if payload.tiene_otras_mascotas else "No",
            "motivo_adopcion": payload.motivo_adopcion,
            "acepta_visita_pre_evaluacion": "Sí",
            "acepta_seguimiento_6_meses": "Sí",
            "acepta_compromiso_por_vida": "Sí",
        },
        telefono_asistencia_whatsapp=_telefono_whatsapp(
            telefono_refugio, f"Hola, consulto sobre mi solicitud {codigo}"
        ),
        mascota_codigo=mascota["codigo_unico"],
        mascota_nombre=mascota["nombre"],
        fecha_registro=datetime.now(timezone.utc),
    )
    store.guardar_solicitud_adopcion(
        {**respuesta.model_dump(mode="json"), "solicitante": payload.model_dump(mode="json")}
    )
    return respuesta


def solicitar_hogar_temporal(payload: SolicitudHogarTemporalRequest) -> SolicitudHogarTemporalResponse:
    mascota = None
    if payload.mascota_id:
        mascota = store.mascota_por_codigo(payload.mascota_id)
        if not mascota:
            raise HTTPException(status_code=404, detail="La mascota indicada no existe")
    codigo = store.next_code("HT")
    telefono_refugio = (
        mascota["custodio_oficial"]["telefono_whatsapp"]
        if mascota
        else store.listar_albergues()[0]["telefono_whatsapp"]
    )
    respuesta = SolicitudHogarTemporalResponse(
        codigo_solicitud=codigo,
        confirmacion="¡Solicitud de hogar temporal Enviada!",
        pasos=_pasos_tracker(),
        resumen_postulacion={
            "mascota": f"{mascota['nombre']} ({mascota['codigo_unico']})" if mascota else "Cualquier mascota en tránsito",
            "tiempo_disponibilidad": payload.tiempo_disponibilidad,
            "tipo_vivienda_espacio": payload.tipo_vivienda_espacio,
            "nombre_completo": payload.nombre_completo,
            "dni": payload.dni,
            "telefono_whatsapp": payload.telefono_whatsapp,
            "distrito_residencia": payload.distrito_residencia,
            "correo_electronico": payload.correo_electronico or "No proporcionado",
        },
        telefono_asistencia_whatsapp=_telefono_whatsapp(
            telefono_refugio, f"Hola, consulto sobre mi solicitud de hogar temporal {codigo}"
        ),
        fecha_registro=datetime.now(timezone.utc),
    )
    store.guardar_solicitud_hogar(
        {**respuesta.model_dump(mode="json"), "solicitante": payload.model_dump(mode="json")}
    )
    return respuesta


def compartir(codigo: str, plataforma: str) -> CompartirResponse:
    detalle = detalle_mascota(codigo)
    enlaces = detalle.enlaces_compartir
    url = getattr(enlaces, plataforma)
    return CompartirResponse(
        codigo_unico=detalle.codigo_unico,
        plataforma=plataforma,
        url=url,
        enlaces=enlaces,
    )
