CAMPANIA_KEYS = {
    "id",
    "titulo",
    "fecha",
    "dia_semana",
    "hora_inicio",
    "hora_fin",
    "distrito",
    "etiquetas",
    "lugar_exacto",
    "organizador",
    "costo_texto",
    "requisitos",
    "nota_adicional",
    "tipo_accion",
    "tipo_servicio",
    "brigada",
    "latitud",
    "longitud",
    "cupos_disponibles",
    "periodo",
}

CITA_PAYLOAD = {
    "campania_id": "CAM-2024-001",
    "nombre_completo": "Vecino de Prueba",
    "telefono_whatsapp": "+51944445555",
    "correo_electronico": "cita@wankapets.pe",
    "distrito_residencia": "El Tambo",
    "cantidad_mascotas": 2,
}

VOLUNTARIO_PAYLOAD = {
    "campania_id": "CAM-2024-005",
    "nombre_completo": "Voluntario de Prueba",
    "correo_electronico": "voluntario@wankapets.pe",
    "telefono_whatsapp": "+51955556666",
    "perfil": "Estudiante de veterinaria",
    "disponibilidad": "Sábados por la mañana",
    "experiencia": "Ninguna",
}

NUEVA_CAMPANIA = {
    "titulo": "Campaña de Prueba",
    "fecha": "2024-07-01",
    "dia_semana": "Lunes",
    "hora_inicio": "09:00",
    "hora_fin": "13:00",
    "distrito": "El Tambo",
    "etiquetas": ["Gratuita"],
    "lugar_exacto": "Parque de Prueba",
    "organizador": "Organizador de Prueba",
    "costo_texto": "Gratuito",
    "requisitos": ["Correa"],
    "nota_adicional": "Nota de prueba",
    "tipo_accion": "AGENDAR_CITA",
    "tipo_servicio": "Consulta Médica Gratuita",
    "brigada": "Brigada de Prueba",
    "latitud": -12.06,
    "longitud": -75.20,
    "cupos_disponibles": 50,
    "periodo": "Julio 2024",
}


def test_listar_campanias_contrato(client):
    respuesta = client.get("/api/campanias")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 6
    assert CAMPANIA_KEYS.issubset(cuerpo[0].keys())


def test_filtro_por_distrito(client):
    respuesta = client.get("/api/campanias", params={"distrito": "Chilca"})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 2
    assert all(item["distrito"] == "Chilca" for item in cuerpo)


def test_filtro_por_tipo_servicio(client):
    respuesta = client.get(
        "/api/campanias", params={"tipo_servicio": "Esterilización / Castración"}
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 2
    assert all(item["tipo_servicio"] == "Esterilización / Castración" for item in cuerpo)


def test_filtro_todas_las_campanias(client):
    respuesta = client.get(
        "/api/campanias", params={"tipo_servicio": "Todas las Campañas"}
    )
    assert respuesta.status_code == 200
    assert len(respuesta.json()) == 6


def test_filtro_por_busqueda(client):
    respuesta = client.get("/api/campanias", params={"busqueda": "Huellitas"})
    assert respuesta.status_code == 200
    assert [item["id"] for item in respuesta.json()] == ["CAM-2024-005"]


def test_obtener_campania(client):
    respuesta = client.get("/api/campanias/CAM-2024-001")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert cuerpo["id"] == "CAM-2024-001"
    assert CAMPANIA_KEYS.issubset(cuerpo.keys())


def test_obtener_campania_inexistente_retorna_404(client):
    respuesta = client.get("/api/campanias/CAM-2099-999")
    assert respuesta.status_code == 404


def test_registrar_campania_como_albergue(client, albergue_token, auth):
    respuesta = client.post(
        "/api/campanias/registrar", json=NUEVA_CAMPANIA, headers=auth(albergue_token)
    )
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["id"] == "CAM-2024-007"
    assert cuerpo["titulo"] == NUEVA_CAMPANIA["titulo"]
    assert CAMPANIA_KEYS.issubset(cuerpo.keys())


def test_registrar_campania_como_veterinaria(client, veterinaria_token, auth):
    respuesta = client.post(
        "/api/campanias/registrar", json=NUEVA_CAMPANIA, headers=auth(veterinaria_token)
    )
    assert respuesta.status_code == 201


def test_registrar_campania_vecino_rechazado(client, vecino_token, auth):
    respuesta = client.post(
        "/api/campanias/registrar", json=NUEVA_CAMPANIA, headers=auth(vecino_token)
    )
    assert respuesta.status_code == 403


def test_agendar_cita_exitosa(client, vecino_token, auth):
    respuesta = client.post(
        "/api/campanias/CAM-2024-001/citas",
        json=CITA_PAYLOAD,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_cita",
        "confirmacion",
        "mensaje",
        "campania_id",
        "campania_titulo",
        "lugar_exacto",
        "fecha",
        "hora_inicio",
        "recordatorio_enviado_a",
        "cupos_restantes",
        "fecha_registro",
    }
    assert cuerpo["confirmacion"] == "Cita Confirmada"
    assert cuerpo["codigo_cita"].startswith("#CITA-")
    assert cuerpo["cupos_restantes"] == 118

    campania = client.get("/api/campanias/CAM-2024-001").json()
    assert campania["cupos_disponibles"] == 118


def test_agendar_cita_sin_token_retorna_401(client):
    respuesta = client.post("/api/campanias/CAM-2024-001/citas", json=CITA_PAYLOAD)
    assert respuesta.status_code == 401


def test_agendar_cita_otro_rol_retorna_403(client, albergue_token, auth):
    respuesta = client.post(
        "/api/campanias/CAM-2024-001/citas",
        json=CITA_PAYLOAD,
        headers=auth(albergue_token),
    )
    assert respuesta.status_code == 403


def test_agendar_cita_mismatch_retorna_400(client, vecino_token, auth):
    payload = {**CITA_PAYLOAD, "campania_id": "CAM-2024-002"}
    respuesta = client.post(
        "/api/campanias/CAM-2024-001/citas", json=payload, headers=auth(vecino_token)
    )
    assert respuesta.status_code == 400


def test_agendar_cita_campania_sin_accion_retorna_400(client, vecino_token, auth):
    payload = {**CITA_PAYLOAD, "campania_id": "CAM-2024-003"}
    respuesta = client.post(
        "/api/campanias/CAM-2024-003/citas", json=payload, headers=auth(vecino_token)
    )
    assert respuesta.status_code == 400


def test_agendar_cita_sin_cupos_retorna_409(client, vecino_token, albergue_token, auth):
    creada = client.post(
        "/api/campanias/registrar",
        json={**NUEVA_CAMPANIA, "cupos_disponibles": 1},
        headers=auth(albergue_token),
    ).json()
    respuesta = client.post(
        f"/api/campanias/{creada['id']}/citas",
        json={**CITA_PAYLOAD, "campania_id": creada["id"], "cantidad_mascotas": 2},
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 409


def test_postular_voluntario_exitoso(client, vecino_token, auth):
    respuesta = client.post(
        "/api/campanias/CAM-2024-005/voluntarios",
        json=VOLUNTARIO_PAYLOAD,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_postulacion",
        "estado",
        "mensaje",
        "campania_id",
        "campania_titulo",
        "perfil",
        "fecha_registro",
    }
    assert cuerpo["codigo_postulacion"].startswith("#VOL-")
    assert cuerpo["perfil"] == "Estudiante de veterinaria"


def test_postular_voluntario_campania_sin_accion_retorna_400(client, vecino_token, auth):
    payload = {**VOLUNTARIO_PAYLOAD, "campania_id": "CAM-2024-001"}
    respuesta = client.post(
        "/api/campanias/CAM-2024-001/voluntarios", json=payload, headers=auth(vecino_token)
    )
    assert respuesta.status_code == 400


def test_postular_voluntario_otro_rol_retorna_403(client, albergue_token, auth):
    respuesta = client.post(
        "/api/campanias/CAM-2024-005/voluntarios",
        json=VOLUNTARIO_PAYLOAD,
        headers=auth(albergue_token),
    )
    assert respuesta.status_code == 403
