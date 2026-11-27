import os
import tempfile
from copy import deepcopy
from io import BytesIO

import pytest

_TMP_UPLOADS = tempfile.mkdtemp(prefix="wankapets-test-uploads-")
os.environ["WANKAPETS_UPLOAD_DIR"] = _TMP_UPLOADS
os.environ["WANKAPETS_BASE_URL"] = "http://testserver"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.repositories.memory_store import store  # noqa: E402


_DATA_ATTRS = (
    "usuarios",
    "mascotas",
    "alertas",
    "campanias",
    "solicitudes_adopcion",
    "solicitudes_hogar",
    "citas",
    "voluntarios",
    "donaciones",
    "notificaciones_alerta",
    "contadores",
    "config_publica",
    "notificaciones_distrito",
    "impacto",
    "albergues",
)

_BASELINE = {name: deepcopy(getattr(store, name)) for name in _DATA_ATTRS}


@pytest.fixture(autouse=True)
def aislar_store():
    for name in _DATA_ATTRS:
        setattr(store, name, deepcopy(_BASELINE[name]))
    yield
    for name in _DATA_ATTRS:
        setattr(store, name, deepcopy(_BASELINE[name]))


@pytest.fixture()
def client():
    with TestClient(app) as test_client:
        yield test_client


def _login(client: TestClient, correo: str, password: str) -> str:
    respuesta = client.post(
        "/api/auth/login",
        json={"correo_electronico": correo, "password": password},
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()["access_token"]


@pytest.fixture()
def vecino_token(client):
    return _login(client, "vecino@wankapets.pe", "Vecino123")


@pytest.fixture()
def albergue_token(client):
    return _login(client, "albergue@wankapets.pe", "Albergue123")


@pytest.fixture()
def veterinaria_token(client):
    return _login(client, "veterinaria@wankapets.pe", "Veterinaria123")


@pytest.fixture()
def auth():
    def _auth(token: str) -> dict[str, str]:
        return {"Authorization": f"Bearer {token}"}

    return _auth


@pytest.fixture()
def imagen_png() -> bytes:
    from PIL import Image

    buffer = BytesIO()
    Image.new("RGB", (48, 48), (120, 80, 60)).save(buffer, format="PNG")
    return buffer.getvalue()


@pytest.fixture()
def alerta_payload() -> dict:
    return {
        "motivo_reporte": "PERDIDA",
        "especie": "Perro",
        "nombre_animal": "Firulais",
        "raza_o_tipo": "Mestizo",
        "sexo": "Macho",
        "tamano": "Mediano (10-20kg)",
        "senas_particulares": "Collar rojo y mancha blanca en el pecho",
        "distrito": "El Tambo",
        "referencia_cruce_calles": "Av. Mariscal Castilla con Circunvalación",
        "fecha_hora_aproximada": "2024-06-01T10:30:00",
        "latitud": -12.0642,
        "longitud": -75.2018,
        "radio_busqueda_km": 2.5,
        "nombre_contacto": "Ana Torres",
        "telefono_whatsapp": "+51912345678",
        "correo_electronico": "ana@wankapets.pe",
        "mantener_numero_visible": True,
        "acepta_difusion_comunitaria": True,
    }


@pytest.fixture()
def form_data():
    def _form(payload: dict) -> dict[str, str]:
        valores: dict[str, str] = {}
        for clave, valor in payload.items():
            if isinstance(valor, bool):
                valores[clave] = "true" if valor else "false"
            else:
                valores[clave] = str(valor)
        return valores

    return _form
