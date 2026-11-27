def test_preflight_permite_angular_localhost_4200(client):
    respuesta = client.options(
        "/api/config/publica",
        headers={
            "Origin": "http://localhost:4200",
            "Access-Control-Request-Method": "GET",
        },
    )
    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == "http://localhost:4200"
    assert respuesta.headers["access-control-allow-credentials"] == "true"


def test_preflight_permite_127_localhost_4200(client):
    respuesta = client.options(
        "/api/auth/login",
        headers={
            "Origin": "http://127.0.0.1:4200",
            "Access-Control-Request-Method": "POST",
        },
    )
    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == "http://127.0.0.1:4200"


def test_respuesta_real_incluye_cabecera_cors(client):
    respuesta = client.get(
        "/api/config/publica", headers={"Origin": "http://localhost:4200"}
    )
    assert respuesta.status_code == 200
    assert respuesta.headers["access-control-allow-origin"] == "http://localhost:4200"
