def test_config_publica_contrato(client):
    respuesta = client.get("/api/config/publica")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {
        "distritos_soportados",
        "lineas_emergencia_24h",
        "alianzas_civicas",
        "enlaces_legales",
    }
    assert "El Tambo" in cuerpo["distritos_soportados"]
    assert "Pilcomayo" in cuerpo["distritos_soportados"]
    assert set(cuerpo["lineas_emergencia_24h"][0].keys()) == {"organismo", "numero"}
    assert set(cuerpo["enlaces_legales"][0].keys()) == {"titulo", "ruta"}
    assert isinstance(cuerpo["alianzas_civicas"], list)
