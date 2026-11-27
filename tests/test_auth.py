REGISTRO_VECINO = {
    "rol": "VECINO",
    "nombre_completo": "Nuevo Vecino de Prueba",
    "dni": "87654321",
    "telefono_whatsapp": "+51912345678",
    "distrito_residencia": "El Tambo",
    "correo_electronico": "nuevo.vecino@wankapets.pe",
    "password": "Secreta123",
    "acepto_compromiso_etico": True,
}

REGISTRO_ALBERGUE = {
    "rol": "ALBERGUE",
    "nombre_albergue": "Albergue de Prueba",
    "ruc_o_registro_comunal": "Reg. Municipal #2024-999",
    "representante_legal": "Representante Legal",
    "capacidad_maxima_animales": 25,
    "ubicacion_direccion": "Av. Prueba 123, El Tambo",
    "telefono_institucional_yape_plin": "+51988776655",
    "correo_institucional": "albergue.prueba@wankapets.pe",
    "password": "Secreta123",
}

REGISTRO_VETERINARIA = {
    "rol": "VETERINARIA",
    "razon_social": "Veterinaria de Prueba",
    "numero_colegiatura_cmvp": "CMVP-12345",
    "direccion_fisica": "Jr. Prueba 456, Chilca",
    "telefono_emergencias": "+51999111222",
    "servicios_disponibles": ["Esterilización", "Vacunación / Desparasit."],
    "correo_director_medico": "veterinaria.prueba@wankapets.pe",
    "password": "Secreta123",
}

USUARIO_KEYS = {
    "id",
    "rol",
    "nombre_completo",
    "correo_electronico",
    "telefono_whatsapp",
    "distrito_residencia",
    "dni",
    "registrado_con_google",
    "creado_en",
}

TOKEN_KEYS = {
    "access_token",
    "token_type",
    "expires_in",
    "rol",
    "nombre",
    "recordar_sesion",
}


def test_registro_vecino_devuelve_contrato_esperado(client):
    respuesta = client.post("/api/auth/registro", json=REGISTRO_VECINO)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"mensaje", "usuario", "access_token", "token_type"}
    assert cuerpo["token_type"] == "bearer"
    assert cuerpo["usuario"]["rol"] == "VECINO"
    assert cuerpo["usuario"]["correo_electronico"] == REGISTRO_VECINO["correo_electronico"]
    assert cuerpo["usuario"]["dni"] == REGISTRO_VECINO["dni"]
    assert USUARIO_KEYS.issubset(cuerpo["usuario"].keys())


def test_registro_albergue(client):
    respuesta = client.post("/api/auth/registro", json=REGISTRO_ALBERGUE)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["usuario"]["rol"] == "ALBERGUE"
    assert cuerpo["usuario"]["correo_electronico"] == REGISTRO_ALBERGUE["correo_institucional"]
    assert USUARIO_KEYS.issubset(cuerpo["usuario"].keys())


def test_registro_veterinaria(client):
    respuesta = client.post("/api/auth/registro", json=REGISTRO_VETERINARIA)
    assert respuesta.status_code == 201
    cuerpo = respuesta.json()
    assert cuerpo["usuario"]["rol"] == "VETERINARIA"
    assert cuerpo["usuario"]["correo_electronico"] == REGISTRO_VETERINARIA["correo_director_medico"]


def test_registro_correo_duplicado_retorna_400(client):
    respuesta = client.post("/api/auth/registro", json=REGISTRO_VECINO)
    assert respuesta.status_code == 201
    duplicado = client.post("/api/auth/registro", json=REGISTRO_VECINO)
    assert duplicado.status_code == 400


def test_registro_telefono_invalido_retorna_422(client):
    payload = {**REGISTRO_VECINO, "telefono_whatsapp": "987654321"}
    respuesta = client.post("/api/auth/registro", json=payload)
    assert respuesta.status_code == 422


def test_registro_password_corta_retorna_422(client):
    payload = {**REGISTRO_VECINO, "password": "123"}
    respuesta = client.post("/api/auth/registro", json=payload)
    assert respuesta.status_code == 422


def test_registro_sin_compromiso_etico_retorna_422(client):
    payload = {**REGISTRO_VECINO, "acepto_compromiso_etico": False}
    respuesta = client.post("/api/auth/registro", json=payload)
    assert respuesta.status_code == 422


def test_login_vecino_seed(client):
    respuesta = client.post(
        "/api/auth/login",
        json={"correo_electronico": "vecino@wankapets.pe", "password": "Vecino123"},
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert TOKEN_KEYS.issubset(cuerpo.keys())
    assert cuerpo["token_type"] == "bearer"
    assert cuerpo["rol"] == "VECINO"
    assert cuerpo["expires_in"] == 60
    assert cuerpo["recordar_sesion"] is False


def test_login_albergue_y_veterinaria(client):
    for correo, password, rol in (
        ("albergue@wankapets.pe", "Albergue123", "ALBERGUE"),
        ("veterinaria@wankapets.pe", "Veterinaria123", "VETERINARIA"),
    ):
        respuesta = client.post(
            "/api/auth/login",
            json={"correo_electronico": correo, "password": password},
        )
        assert respuesta.status_code == 200
        assert respuesta.json()["rol"] == rol


def test_login_recordar_sesion_extiende_expiracion(client):
    respuesta = client.post(
        "/api/auth/login",
        json={
            "correo_electronico": "vecino@wankapets.pe",
            "password": "Vecino123",
            "recordar_sesion": True,
        },
    )
    assert respuesta.status_code == 200
    assert respuesta.json()["recordar_sesion"] is True
    assert respuesta.json()["expires_in"] == 60 * 24 * 30


def test_login_password_incorrecta_retorna_401(client):
    respuesta = client.post(
        "/api/auth/login",
        json={"correo_electronico": "vecino@wankapets.pe", "password": "incorrecta"},
    )
    assert respuesta.status_code == 401


def test_google_crea_vecino_si_no_existe(client):
    respuesta = client.post(
        "/api/auth/google",
        json={
            "correo_electronico": "google.nuevo@wankapets.pe",
            "nombre_completo": "Usuario Google",
        },
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert TOKEN_KEYS.issubset(cuerpo.keys())
    assert cuerpo["rol"] == "VECINO"
    assert cuerpo["nombre"] == "Usuario Google"


def test_recuperar_password_correo_existente(client):
    respuesta = client.post(
        "/api/auth/recuperar-password",
        json={"correo_electronico": "vecino@wankapets.pe"},
    )
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"mensaje", "codigo_referencia", "expira_en_minutos"}
    assert cuerpo["expira_en_minutos"] == 30
    assert cuerpo["codigo_referencia"].startswith("#REC-")


def test_recuperar_password_correo_inexistente_retorna_404(client):
    respuesta = client.post(
        "/api/auth/recuperar-password",
        json={"correo_electronico": "nadie@wankapets.pe"},
    )
    assert respuesta.status_code == 404


def test_validar_reniec(client):
    respuesta = client.get("/api/auth/validar-reniec/12345678")
    assert respuesta.status_code == 200
    cuerpo = respuesta.json()
    assert set(cuerpo.keys()) == {"dni", "valido", "nombre_completo", "distrito", "mensaje"}
    assert cuerpo["dni"] == "12345678"
    assert cuerpo["valido"] is True


def test_validar_reniec_dni_invalido_retorna_422(client):
    respuesta = client.get("/api/auth/validar-reniec/123")
    assert respuesta.status_code == 422
