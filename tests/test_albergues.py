RESUMEN_KEYS = {
    "id",
    "nombre",
    "distrito",
    "direccion",
    "estado_alerta",
    "animales_actuales",
    "capacidad_maxima",
    "porcentaje_ocupacion",
    "foto_principal",
    "telefono_whatsapp",
}

DETALLE_KEYS = RESUMEN_KEYS | {
    "ruc_registro",
    "coordinadora",
    "anio_fundacion",
    "mision",
    "cupos_reservados_emergencias",
    "infraestructura",
    "necesidades_del_mes",
    "puntos_acopio",
    "latitud",
    "longitud",
    "horario_visitas",
    "horario_voluntariado",
    "balance_mensual_auditado",
}

DONACION_PAYLOAD = {
    "albergue_id": "ALB-001",
    "nombre_donante": "Donante de Prueba",
    "correo_electronico": "donante@wankapets.pe",
    "monto": 100.0,
    "metodo": "Yape",
    "mensaje": "Apoyo mensual",
}


def test_listar_albergues_contrato(client):
    respuesta = client.get("/api/albergues")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 3
    assert RESUMEN_KEYS.issubset(cuerpo[0].keys())


def test_detalle_albergue_contrato(client):
    respuesta = client.get("/api/albergues/ALB-001")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["id"] == "ALB-001"
    assert DETALLE_KEYS.issubset(cuerpo.keys())
    assert set(cuerpo["balance_mensual_auditado"].keys()) == {
        "periodo",
        "ingresos_soles",
        "gastos_soles",
        "saldo_soles",
        "moneda",
        "garantia",
        "auditado_por",
        "actualizado_en",
    }
    assert set(cuerpo["infraestructura"][0].keys()) == {
        "area",
        "titulo",
        "descripcion",
        "foto",
    }
    assert set(cuerpo["necesidades_del_mes"][0].keys()) == {
        "categoria",
        "urgencia",
        "detalle",
    }
    assert set(cuerpo["puntos_acopio"][0].keys()) == {
        "direccion",
        "horarios",
        "contacto",
    }


def test_detalle_albergue_inexistente_retorna_404(client):
    respuesta = client.get("/api/albergues/ALB-999")
    assert respuesta.status_code == 404


def test_donacion_actualiza_balance(client, vecino_token, auth):
    antes = client.get("/api/albergues/ALB-001").json()["balance_mensual_auditado"]
    respuesta = client.post(
        "/api/albergues/donaciones", json=DONACION_PAYLOAD, headers=auth(vecino_token)
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_donacion",
        "estado",
        "mensaje",
        "albergue_id",
        "albergue_nombre",
        "monto",
        "metodo",
        "referencia_pago",
        "balance_mensual_actualizado",
        "garantia_wankapets",
        "fecha_registro",
    }
    assert cuerpo["codigo_donacion"].startswith("#DON-")
    assert cuerpo["metodo"] == "Yape"
    assert cuerpo["monto"] == 100.0
    assert cuerpo["referencia_pago"].startswith("YAPE-")
    assert cuerpo["balance_mensual_actualizado"]["ingresos_soles"] == antes["ingresos_soles"] + 100.0
    assert cuerpo["balance_mensual_actualizado"]["saldo_soles"] == antes["saldo_soles"] + 100.0

    despues = client.get("/api/albergues/ALB-001").json()["balance_mensual_auditado"]
    assert despues["ingresos_soles"] == antes["ingresos_soles"] + 100.0


def test_donacion_sin_token_retorna_401(client):
    respuesta = client.post("/api/albergues/donaciones", json=DONACION_PAYLOAD)
    assert respuesta.status_code == 401


def test_donacion_otro_rol_retorna_403(client, albergue_token, auth):
    respuesta = client.post(
        "/api/albergues/donaciones", json=DONACION_PAYLOAD, headers=auth(albergue_token)
    )
    assert respuesta.status_code == 403


def test_donacion_metodo_invalido_retorna_422(client, vecino_token, auth):
    respuesta = client.post(
        "/api/albergues/donaciones",
        json={**DONACION_PAYLOAD, "metodo": "Tarjeta"},
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 422


def test_donacion_monto_invalido_retorna_422(client, vecino_token, auth):
    respuesta = client.post(
        "/api/albergues/donaciones",
        json={**DONACION_PAYLOAD, "monto": 0},
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 422


def test_donacion_albergue_inexistente_retorna_404(client, vecino_token, auth):
    respuesta = client.post(
        "/api/albergues/donaciones",
        json={**DONACION_PAYLOAD, "albergue_id": "ALB-999"},
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 404
