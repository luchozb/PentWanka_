from urllib.parse import quote

ALERTA_KEYS = {
    "motivo_reporte",
    "especie",
    "nombre_animal",
    "raza_o_tipo",
    "sexo",
    "tamano",
    "senas_particulares",
    "distrito",
    "referencia_cruce_calles",
    "fecha_hora_aproximada",
    "latitud",
    "longitud",
    "radio_busqueda_km",
    "nombre_contacto",
    "telefono_whatsapp",
    "correo_electronico",
    "mantener_numero_visible",
    "acepta_difusion_comunitaria",
    "codigo_expediente",
    "codigo_afiche",
    "etiqueta",
    "banner_afiche",
    "estado",
    "foto_url",
    "afiche_url",
    "qr_url",
    "enlace_difusion_whatsapp",
    "notificacion",
    "veterinarias_notificadas",
    "brigadas_notificadas",
    "creado_en",
}


def _ruta(codigo: str, sufijo: str = "") -> str:
    return f"/api/alertas/{quote(codigo, safe='')}{sufijo}"


def _publicar(client, alerta_payload, form_data, imagen_png, **overrides):
    payload = {**alerta_payload, **overrides}
    return client.post(
        "/api/alertas",
        data=form_data(payload),
        files={"fotografia": ("foto.png", imagen_png, "image/png")},
    )


def test_vista_previa_contrato(client, alerta_payload):
    respuesta = client.post("/api/alertas/vista-previa", json=alerta_payload)
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "etiqueta",
        "banner_afiche",
        "titulo_afiche",
        "texto_afiche",
        "distrito",
        "radio_busqueda_km",
        "listo_para_publicar",
    }
    assert cuerpo["etiqueta"] == "ALERTA ROJA"
    assert cuerpo["distrito"] == "El Tambo"
    assert cuerpo["listo_para_publicar"] is True


def test_vista_previa_motivo_invalido_retorna_422(client, alerta_payload):
    respuesta = client.post(
        "/api/alertas/vista-previa",
        json={**alerta_payload, "motivo_reporte": "OTRO"},
    )
    assert respuesta.status_code == 422


def test_publicar_alerta_multipart_contrato(client, alerta_payload, form_data, imagen_png):
    respuesta = _publicar(client, alerta_payload, form_data, imagen_png)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == ALERTA_KEYS
    assert cuerpo["codigo_expediente"] == "#WNK-2024-098"
    assert cuerpo["codigo_afiche"] == "#HK-8842"
    assert cuerpo["etiqueta"] == "ALERTA ROJA"
    assert cuerpo["banner_afiche"] == "ALERTA HUANCAYO: SE BUSCA"
    assert cuerpo["estado"] == "Activa"
    assert cuerpo["foto_url"].startswith("/uploads/")
    assert cuerpo["afiche_url"].startswith("/uploads/")
    assert cuerpo["qr_url"].startswith("/uploads/")
    assert cuerpo["enlace_difusion_whatsapp"].startswith("https://wa.me/")
    assert cuerpo["veterinarias_notificadas"] == 14
    assert cuerpo["brigadas_notificadas"] == 6
    assert cuerpo["nombre_animal"] == "Firulais"
    assert cuerpo["mantener_numero_visible"] is True


def test_publicar_alerta_hallazgo_cambia_etiqueta(client, alerta_payload, form_data, imagen_png):
    respuesta = _publicar(
        client, alerta_payload, form_data, imagen_png, motivo_reporte="HALLAZGO"
    )
    assert respuesta.status_code == 201
    assert respuesta.json()["etiqueta"] == "HALLAZGO"


def test_publicar_alerta_distrito_invalido_retorna_422(
    client, alerta_payload, form_data, imagen_png
):
    respuesta = _publicar(client, alerta_payload, form_data, imagen_png, distrito="Pilcomayo")
    assert respuesta.status_code == 422


def test_listar_y_obtener_alerta(client, alerta_payload, form_data, imagen_png):
    publicada = _publicar(client, alerta_payload, form_data, imagen_png).json()
    listado = client.get("/api/alertas")
    assert listado.status_code == 200
    assert publicada["codigo_expediente"] in [
        item["codigo_expediente"] for item in listado.json()
    ]

    detalle = client.get(_ruta(publicada["codigo_expediente"]))
    assert detalle.status_code == 200
    assert detalle.json()["codigo_expediente"] == publicada["codigo_expediente"]
    assert set(detalle.json().keys()) == ALERTA_KEYS


def test_obtener_alerta_inexistente_retorna_404(client):
    respuesta = client.get(_ruta("#WNK-2024-999"))
    assert respuesta.status_code == 404


def test_descargar_afiche_png(client, alerta_payload, form_data, imagen_png):
    publicada = _publicar(client, alerta_payload, form_data, imagen_png).json()
    respuesta = client.get(_ruta(publicada["codigo_expediente"], "/afiche"))
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"].startswith("image/png")
    assert len(respuesta.content) > 0


def test_enlace_grupos(client, alerta_payload, form_data, imagen_png):
    publicada = _publicar(client, alerta_payload, form_data, imagen_png).json()
    respuesta = client.get(_ruta(publicada["codigo_expediente"], "/enlace-grupos"))
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "codigo_expediente",
        "enlace_difusion_whatsapp",
        "mensaje",
        "url_expediente",
    }
    assert cuerpo["codigo_expediente"] == publicada["codigo_expediente"]
    assert cuerpo["enlace_difusion_whatsapp"].startswith("https://wa.me/")
