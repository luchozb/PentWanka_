import re
from typing import Annotated, Literal

from pydantic import BeforeValidator, Field

from app.core.config import settings


DistritoResidencia = Literal["El Tambo", "Chilca", "Huancayo Centro", "Pilcomayo", "San Jerónimo"]
DistritoAlerta = Literal["El Tambo", "Chilca", "Huancayo Centro", "San Jerónimo"]
EspecieAnimal = Literal["Perro", "Gato", "Otro"]
SexoAnimal = Literal["Macho", "Hembra"]
TamanoAnimal = Literal["Pequeño", "Mediano", "Grande"]
TamanoReporte = Literal["Pequeño", "Mediano (10-20kg)", "Grande"]
NivelEnergia = Literal["Bajo", "Medio", "Medio-Alto", "Alto"]


def normalizar_telefono(value: object) -> object:
    if isinstance(value, str):
        return re.sub(r"\s+", "", value.strip())
    return value


def normalizar_codigo(value: object) -> object:
    if isinstance(value, str):
        return value.strip()
    return value


TelefonoPeru = Annotated[
    str,
    BeforeValidator(normalizar_telefono),
    Field(pattern=r"^\+519\d{8}$", examples=["+51987654321"]),
]
CorreoElectronico = Annotated[
    str, Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", examples=["vecino@wankapets.pe"])
]
Dni = Annotated[str, Field(pattern=r"^\d{8}$", examples=["12345678"])]
Password = Annotated[str, Field(min_length=6)]
CodigoMascota = Annotated[str, BeforeValidator(normalizar_codigo), Field(pattern=r"^#(ADOP|HT|WNK)-\d{4}-\d{3}$")]
CodigoExpediente = Annotated[str, BeforeValidator(normalizar_codigo), Field(pattern=r"^#WNK-\d{4}-\d{3}$")]


def url_publica(ruta: str) -> str:
    return f"{settings.BASE_URL}{ruta}"
