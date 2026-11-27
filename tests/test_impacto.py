def test_impacto_contrato_por_defecto(client):
    respuesta = client.get("/api/observatorio/impacto")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "periodo",
        "kpis",
        "trazabilidad_distritos",
        "muro_transparencia",
    }
    assert cuerpo["periodo"] == "TODO_2024"
    assert set(cuerpo["kpis"].keys()) == {
        "mascotas_rescatadas",
        "adopciones_responsables",
        "reencuentros_exitosos",
        "campanas_veterinarias",
    }
    assert set(cuerpo["kpis"]["mascotas_rescatadas"].keys()) == {"valor", "detalle"}
    assert set(cuerpo["trazabilidad_distritos"][0].keys()) == {
        "distrito",
        "porcentaje",
        "conteo",
    }
    assert set(cuerpo["muro_transparencia"][0].keys()) == {
        "id",
        "nombre_mascota",
        "foto_antes",
        "foto_despues",
        "historia",
        "estado",
        "costo_medico",
        "etiqueta_auditoria",
        "distrito",
        "fecha",
    }


def test_impacto_periodos_soportados(client):
    for periodo in ("TODO_2024", "ULTIMO_TRIMESTRE", "ESTE_MES"):
        respuesta = client.get("/api/observatorio/impacto", params={"periodo": periodo})
        assert respuesta.status_code == 200
        assert respuesta.json()["periodo"] == periodo


def test_impacto_periodo_invalido_retorna_422(client):
    respuesta = client.get("/api/observatorio/impacto", params={"periodo": "ANIO_2020"})
    assert respuesta.status_code == 422
