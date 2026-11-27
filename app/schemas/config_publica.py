from pydantic import BaseModel


class LineaEmergencia(BaseModel):
    organismo: str
    numero: str


class EnlaceLegal(BaseModel):
    titulo: str
    ruta: str


class ConfigPublicaResponse(BaseModel):
    distritos_soportados: list[str]
    lineas_emergencia_24h: list[LineaEmergencia]
    alianzas_civicas: list[str]
    enlaces_legales: list[EnlaceLegal]
