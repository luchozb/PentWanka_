from urllib.parse import quote

RESUMEN_KEYS = {
    "codigo_unico",
    "nombre",
    "frase_corta",
    "especie",
    "raza",
    "edad_texto",
    "edad_categoria",
    "sexo",
    "tamano_y_peso",
    "tamano",
    "pelaje",
    "microchip",
    "verificado_wankapets",
    "distrito",
    "fecha_ingreso_adopcion",
    "evaluacion_conductual_superada",
    "categoria",
    "etiqueta",
    "foto_principal",
    "whatsapp_directo",
}

DETALLE_KEYS = RESUMEN_KEYS | {
    "galeria_fotos",
    "ficha_medica",
    "historia_rescate",
    "personalidad",
    "custodio_oficial",
    "enlaces_compartir",
}

ADOPCION_PAYLOAD = {
    "mascota_id": "#ADOP-2024-088",
    "nombre_completo": "Postulante de Prueba",
    "dni": "11223344",
    "telefono_whatsapp": "+51911112222",
    "distrito_residencia": "El Tambo",
    "tipo_vivienda": "Casa con patio",
    "tiene_otras_mascotas": False,
    "motivo_adopcion": "Quiero darle un hogar responsable y mucho amor",
    "acepta_visita_pre_evaluacion": True,
    "acepta_seguimiento_6_meses": True,
    "acepta_compromiso_por_vida": True,
}

HOGAR_TEMPORAL_PAYLOAD = {
    "mascota_id": "#HT-2024-014",
    "tiempo_disponibilidad": "2 semanas",
    "tipo_vivienda_espacio": "Departamento con balcón",
    "nombre_completo": "Hogar Temporal de Prueba",
    "dni": "55667788",
    "telefono_whatsapp": "+51933334444",
    "distrito_residencia": "Chilca",
    "correo_electronico": "temporal@wankapets.pe",
}


def _ruta(codigo: str, sufijo: str = "") -> str:
    return f"/api/mascotas/{quote(codigo, safe='')}{sufijo}"


def test_metricas_hero(client):
    respuesta = client.get("/api/mascotas/metricas-hero")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "adopciones_realizadas",
        "reencuentros_exitosos",
        "porcentaje_auditado",
    }
    assert isinstance(cuerpo["reencuentros_exitosos"], int)


def test_reportes_perdidos(client):
    respuesta = client.get("/api/mascotas/reportes-perdidos")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 2
    assert all(item["categoria"] == "Perdido" for item in cuerpo)
    assert RESUMEN_KEYS.issubset(cuerpo[0].keys())


def test_hogares_temporales(client):
    respuesta = client.get("/api/mascotas/hogares-temporales")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 2
    assert all(item["categoria"] == "Hogar Temporal" for item in cuerpo)


def test_catalogo_por_defecto_solo_adopcion(client):
    respuesta = client.get("/api/mascotas/catalogo")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert len(cuerpo) == 3
    assert all(item["categoria"] == "Adopción" for item in cuerpo)


def test_catalogo_filtro_especie(client):
    respuesta = client.get("/api/mascotas/catalogo", params={"especie": "Gato"})
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert [item["nombre"] for item in cuerpo] == ["Mila"]


def test_catalogo_filtro_edad(client):
    respuesta = client.get("/api/mascotas/catalogo", params={"edad": "Adulto"})
    assert respuesta.status_code == 200
    assert [item["nombre"] for item in respuesta.json()] == ["Rocky"]


def test_catalogo_filtro_tamano(client):
    respuesta = client.get("/api/mascotas/catalogo", params={"tamano": "Pequeño"})
    assert respuesta.status_code == 200
    assert [item["nombre"] for item in respuesta.json()] == ["Mila"]


def test_catalogo_filtro_distrito(client):
    respuesta = client.get("/api/mascotas/catalogo", params={"distrito": "Chilca"})
    assert respuesta.status_code == 200
    assert [item["nombre"] for item in respuesta.json()] == ["Mila"]


def test_catalogo_especie_invalida_retorna_422(client):
    respuesta = client.get("/api/mascotas/catalogo", params={"especie": "Dragon"})
    assert respuesta.status_code == 422


def test_detalle_mascota_contrato_completo(client):
    respuesta = client.get(_ruta("#ADOP-2024-088"))
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert DETALLE_KEYS.issubset(cuerpo.keys())
    assert cuerpo["codigo_unico"] == "#ADOP-2024-088"
    assert cuerpo["nombre"] == "Chaski"
    assert isinstance(cuerpo["galeria_fotos"], list)
    assert set(cuerpo["ficha_medica"].keys()) == {
        "resumen_sanitario",
        "vacuna_sextuple",
        "vacuna_antirrabica",
        "esterilizacion",
        "desparasitacion_integral",
    }
    assert set(cuerpo["personalidad"].keys()) == {
        "con_ninos",
        "con_otros_perros",
        "nivel_energia",
        "educacion",
    }
    assert set(cuerpo["custodio_oficial"].keys()) == {
        "nombre",
        "direccion",
        "coordinador",
        "cantidad_animales",
        "horario_visitas",
        "latitud",
        "longitud",
        "telefono_whatsapp",
    }
    assert set(cuerpo["enlaces_compartir"].keys()) == {
        "url_base",
        "facebook",
        "whatsapp",
        "copiar_link",
    }
    assert cuerpo["whatsapp_directo"].startswith("https://wa.me/")


def test_detalle_mascota_inexistente_retorna_404(client):
    respuesta = client.get(_ruta("#ADOP-2024-999"))
    assert respuesta.status_code == 404


def test_compartir_mascota_whatsapp(client):
    respuesta = client.get(
        _ruta("#ADOP-2024-088", "/compartir"), params={"plataforma": "whatsapp"}
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"codigo_unico", "plataforma", "url", "enlaces"}
    assert cuerpo["plataforma"] == "whatsapp"
    assert cuerpo["url"].startswith("https://wa.me/")


def test_compartir_plataforma_invalida_retorna_422(client):
    respuesta = client.get(
        _ruta("#ADOP-2024-088", "/compartir"), params={"plataforma": "telegram"}
    )
    assert respuesta.status_code == 422


def test_solicitar_adopcion_requiere_vecino(client):
    sin_token = client.post(_ruta("#ADOP-2024-088", "/solicitar-adopcion"), json=ADOPCION_PAYLOAD)
    assert sin_token.status_code == 401


def test_solicitar_adopcion_rechaza_otro_rol(client, albergue_token, auth):
    respuesta = client.post(
        _ruta("#ADOP-2024-088", "/solicitar-adopcion"),
        json=ADOPCION_PAYLOAD,
        headers=auth(albergue_token),
    )
    assert respuesta.status_code == 403


def test_solicitar_adopcion_exitosa(client, vecino_token, auth):
    respuesta = client.post(
        _ruta("#ADOP-2024-088", "/solicitar-adopcion"),
        json=ADOPCION_PAYLOAD,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_solicitud",
        "estado",
        "pasos",
        "resumen_postulacion",
        "telefono_asistencia_whatsapp",
        "mascota_codigo",
        "mascota_nombre",
        "fecha_registro",
    }
    assert cuerpo["codigo_solicitud"].startswith("#SOL-")
    assert cuerpo["mascota_codigo"] == "#ADOP-2024-088"
    assert cuerpo["mascota_nombre"] == "Chaski"
    assert len(cuerpo["pasos"]) == 3
    assert set(cuerpo["pasos"][0].keys()) == {"numero", "nombre", "estado", "detalle"}
    assert cuerpo["resumen_postulacion"]["nombre_completo"] == ADOPCION_PAYLOAD["nombre_completo"]
    assert cuerpo["resumen_postulacion"]["tiene_otras_mascotas"] == "No"


def test_solicitar_adopcion_codigo_mismatch_retorna_400(client, vecino_token, auth):
    payload = {**ADOPCION_PAYLOAD, "mascota_id": "#ADOP-2024-089"}
    respuesta = client.post(
        _ruta("#ADOP-2024-088", "/solicitar-adopcion"),
        json=payload,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 400


def test_solicitar_hogar_temporal_exitoso(client, vecino_token, auth):
    respuesta = client.post(
        "/api/mascotas/solicitudes/hogar-temporal",
        json=HOGAR_TEMPORAL_PAYLOAD,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_solicitud",
        "confirmacion",
        "pasos",
        "resumen_postulacion",
        "telefono_asistencia_whatsapp",
        "fecha_registro",
    }
    assert cuerpo["confirmacion"] == "¡Solicitud de hogar temporal Enviada!"
    assert cuerpo["codigo_solicitud"].startswith("#HT-")


def test_solicitar_hogar_temporal_sin_mascota(client, vecino_token, auth):
    payload = {k: v for k, v in HOGAR_TEMPORAL_PAYLOAD.items() if k != "mascota_id"}
    respuesta = client.post(
        "/api/mascotas/solicitudes/hogar-temporal",
        json=payload,
        headers=auth(vecino_token),
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["resumen_postulacion"]["mascota"] == "Cualquier mascota en tránsito"


def test_solicitar_hogar_temporal_requiere_vecino(client):
    respuesta = client.post(
        "/api/mascotas/solicitudes/hogar-temporal", json=HOGAR_TEMPORAL_PAYLOAD
    )
    assert respuesta.status_code == 401
