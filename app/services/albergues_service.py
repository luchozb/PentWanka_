from datetime import datetime, timezone
import secrets

from fastapi import HTTPException, status

from app.repositories.memory_store import store
from app.schemas.albergues import AlbergueDetalle, AlbergueResumen, DonacionRequest, DonacionResponse


def listar_albergues() -> list[AlbergueResumen]:
    return [AlbergueResumen.model_validate(a) for a in store.listar_albergues()]


def obtener_albergue(albergue_id: str) -> AlbergueDetalle:
    albergue = store.albergue_por_id(albergue_id)
    if not albergue:
        raise HTTPException(status_code=404, detail="Albergue no encontrado")
    return AlbergueDetalle.model_validate(albergue)


def registrar_donacion(payload: DonacionRequest) -> DonacionResponse:
    albergue = store.albergue_por_id(payload.albergue_id)
    if not albergue:
        raise HTTPException(status_code=404, detail="Albergue no encontrado")
    codigo = store.next_code("DON")
    referencia = f"{payload.metodo.upper()}-{secrets.token_hex(4).upper()}"
    donacion = {
        "codigo_donacion": codigo,
        "estado": "Registrada",
        "mensaje": "Donación registrada y vinculada al balance mensual auditado",
        "albergue_id": albergue["id"],
        "albergue_nombre": albergue["nombre"],
        "monto": payload.monto,
        "metodo": payload.metodo,
        "referencia_pago": referencia,
        "garantia_wankapets": "Garantía WankaPets · balance auditado",
        "fecha_registro": datetime.now(timezone.utc),
        "donante": payload.model_dump(mode="json"),
    }
    store.registrar_donacion(donacion)
    albergue_actualizado = store.albergue_por_id(payload.albergue_id)
    return DonacionResponse(
        codigo_donacion=codigo,
        estado=donacion["estado"],
        mensaje=donacion["mensaje"],
        albergue_id=albergue["id"],
        albergue_nombre=albergue["nombre"],
        monto=payload.monto,
        metodo=payload.metodo,
        referencia_pago=referencia,
        balance_mensual_actualizado=albergue_actualizado["balance_mensual_auditado"],
        garantia_wankapets=donacion["garantia_wankapets"],
        fecha_registro=donacion["fecha_registro"],
    )
