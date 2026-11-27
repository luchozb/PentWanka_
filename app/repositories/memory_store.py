from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import threading

from passlib.context import CryptContext

from app.core.config import settings


_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def _font(size: int):
    from PIL import ImageFont

    candidates = [
        "C:/Windows/Fonts/Arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def _imagen_semilla(nombre: str, texto: str, color: tuple[int, int, int]) -> str:
    from PIL import Image, ImageDraw

    directorio = settings.UPLOAD_DIR / "seed"
    directorio.mkdir(parents=True, exist_ok=True)
    ruta = directorio / f"{nombre}.png"
    if not ruta.exists():
        imagen = Image.new("RGB", (800, 600), color)
        dibujo = ImageDraw.Draw(imagen)
        dibujo.rectangle((0, 0, 799, 90), fill=(20, 36, 56))
        dibujo.text((28, 26), "WankaPets Huancayo", fill=(255, 255, 255), font=_font(30))
        dibujo.text((28, 150), texto, fill=(255, 255, 255), font=_font(34))
        dibujo.text((28, 520), "Valle del Mantaro - Junin", fill=(226, 232, 240), font=_font(22))
        imagen.save(ruta)
    return f"/uploads/seed/{nombre}.png"


def _salud(detalle: str, estado: str = "Al día") -> dict:
    return {"estado": estado, "detalle": detalle}


def _ficha(
    sextuple: str,
    antirrabica: str,
    esterilizacion: str,
    desparasitacion: str,
) -> dict:
    return {
        "resumen_sanitario": "100% Al Día",
        "vacuna_sextuple": _salud(sextuple),
        "vacuna_antirrabica": _salud(antirrabica),
        "esterilizacion": _salud(esterilizacion),
        "desparasitacion_integral": _salud(desparasitacion),
    }


def _personalidad(
    ninos: tuple[int, str],
    perros: tuple[int, str],
    energia: tuple[str, str],
    educacion: tuple[str, str],
) -> dict:
    return {
        "con_ninos": {"puntuacion": ninos[0], "descripcion": ninos[1]},
        "con_otros_perros": {"puntuacion": perros[0], "descripcion": perros[1]},
        "nivel_energia": {"nivel": energia[0], "descripcion": energia[1]},
        "educacion": {"nivel": educacion[0], "descripcion": educacion[1]},
    }


def _custodio(
    nombre: str,
    direccion: str,
    coordinador: str,
    cantidad: int,
    horario: str,
    latitud: float,
    longitud: float,
    whatsapp: str,
) -> dict:
    return {
        "nombre": nombre,
        "direccion": direccion,
        "coordinador": coordinador,
        "cantidad_animales": cantidad,
        "horario_visitas": horario,
        "latitud": latitud,
        "longitud": longitud,
        "telefono_whatsapp": whatsapp,
    }


class MemoryStore:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.usuarios: dict[str, dict] = {}
        self.mascotas: list[dict] = []
        self.alertas: dict[str, dict] = {}
        self.campanias: list[dict] = []
        self.solicitudes_adopcion: dict[str, dict] = {}
        self.solicitudes_hogar: dict[str, dict] = {}
        self.citas: dict[str, dict] = {}
        self.voluntarios: dict[str, dict] = {}
        self.donaciones: dict[str, dict] = {}
        self.notificaciones_alerta: dict[str, dict] = {}
        self.contadores: dict[str, int] = {
            "SOL": 0,
            "HT": 0,
            "ALERTA": 97,
            "AFICHE": 8841,
            "CITA": 0,
            "VOL": 0,
            "DON": 0,
            "REC": 0,
            "CAM": 6,
        }
        self.config_publica = {
            "distritos_soportados": [
                "Huancayo Centro",
                "El Tambo",
                "Chilca",
                "Pilcomayo",
                "San Jerónimo",
            ],
            "lineas_emergencia_24h": [
                {"organismo": "Serenazgo Huancayo", "numero": "(064) 211020"},
                {"organismo": "Policía Canina & Rescate", "numero": "964 123 456"},
                {"organismo": "Central Albergues Aliados", "numero": "(064) 248900"},
            ],
            "alianzas_civicas": [
                "Municipalidad Provincial de Huancayo",
                "Colegio Médico Veterinario de Junín",
                "Red de Voluntarios del Valle del Mantaro",
                "Clínicas Veterinarias Solidarias",
            ],
            "enlaces_legales": [
                {"titulo": "Términos de Adopción", "ruta": "/legal/terminos-adopcion"},
                {"titulo": "Transparencia de Donaciones", "ruta": "/legal/transparencia-donaciones"},
                {"titulo": "Protocolo de Denuncias", "ruta": "/legal/protocolo-denuncias"},
            ],
        }
        self.notificaciones_distrito = {
            "El Tambo": {"veterinarias": 14, "brigadas": 6},
            "Chilca": {"veterinarias": 8, "brigadas": 4},
            "Huancayo Centro": {"veterinarias": 11, "brigadas": 5},
            "San Jerónimo": {"veterinarias": 6, "brigadas": 3},
        }
        self.impacto = self._sembrar_impacto()
        self._sembrar_usuarios()
        self._sembrar_mascotas()
        self._sembrar_campanias()
        self._sembrar_albergues()

    def next_code(self, tipo: str) -> str:
        plantillas = {
            "SOL": lambda n: f"#SOL-2024-WNK-{n:03d}",
            "HT": lambda n: f"#HT-2024-WNK-{n:03d}",
            "ALERTA": lambda n: f"#WNK-2024-{n:03d}",
            "AFICHE": lambda n: f"#HK-{n:04d}",
            "CITA": lambda n: f"#CITA-2024-{n:03d}",
            "VOL": lambda n: f"#VOL-2024-{n:03d}",
            "DON": lambda n: f"#DON-2024-{n:03d}",
            "REC": lambda n: f"#REC-2024-{n:03d}",
            "CAM": lambda n: f"CAM-2024-{n:03d}",
        }
        with self._lock:
            self.contadores[tipo] += 1
            return plantillas[tipo](self.contadores[tipo])

    def _sembrar_usuarios(self) -> None:
        ahora = datetime.now(timezone.utc).isoformat()
        self.usuarios = {
            "vecino@wankapets.pe": {
                "id": "USR-001",
                "rol": "VECINO",
                "nombre_completo": "María Rojas",
                "correo_electronico": "vecino@wankapets.pe",
                "password_hash": _pwd_context.hash("Vecino123"),
                "telefono_whatsapp": "+51987654321",
                "distrito_residencia": "El Tambo",
                "dni": "12345678",
                "acepto_compromiso_etico": True,
                "registrado_con_google": False,
                "creado_en": ahora,
            },
            "albergue@wankapets.pe": {
                "id": "USR-002",
                "rol": "ALBERGUE",
                "nombre_completo": "Albergue Huellitas del Mantaro",
                "correo_electronico": "albergue@wankapets.pe",
                "password_hash": _pwd_context.hash("Albergue123"),
                "telefono_whatsapp": "+51988776655",
                "distrito_residencia": "El Tambo",
                "registrado_con_google": False,
                "creado_en": ahora,
            },
            "veterinaria@wankapets.pe": {
                "id": "USR-003",
                "rol": "VETERINARIA",
                "nombre_completo": "Clínica Veterinaria Solidaria Junín",
                "correo_electronico": "veterinaria@wankapets.pe",
                "password_hash": _pwd_context.hash("Veterinaria123"),
                "telefono_whatsapp": "+51999111222",
                "distrito_residencia": "Huancayo Centro",
                "registrado_con_google": False,
                "creado_en": ahora,
            },
        }

    def _sembrar_impacto(self) -> dict:
        return {
            "periodos": {
                "TODO_2024": {
                    "mascotas_rescatadas": {"valor": "1,420+", "detalle": "Rescates documentados en el Valle del Mantaro"},
                    "adopciones_responsables": {"valor": "418", "detalle": "100% Auditado"},
                    "reencuentros_exitosos": {"valor": "94", "detalle": "Familias reunidas con seguimiento verificado"},
                    "campanas_veterinarias": {"valor": "38", "detalle": "+1,500+ Dosis aplicadas"},
                },
                "ULTIMO_TRIMESTRE": {
                    "mascotas_rescatadas": {"valor": "128", "detalle": "Rescates en los últimos tres meses"},
                    "adopciones_responsables": {"valor": "39", "detalle": "100% Auditado"},
                    "reencuentros_exitosos": {"valor": "12", "detalle": "Familias reunidas en el trimestre"},
                    "campanas_veterinarias": {"valor": "4", "detalle": "+180 Dosis aplicadas"},
                },
                "ESTE_MES": {
                    "mascotas_rescatadas": {"valor": "47", "detalle": "Rescates registrados este mes"},
                    "adopciones_responsables": {"valor": "14", "detalle": "100% Auditado"},
                    "reencuentros_exitosos": {"valor": "4", "detalle": "Familias reunidas este mes"},
                    "campanas_veterinarias": {"valor": "2", "detalle": "+90 Dosis aplicadas"},
                },
            },
            "distritos": [
                {"distrito": "El Tambo", "porcentaje": 48, "conteo": 230},
                {"distrito": "Chilca", "porcentaje": 32, "conteo": 154},
                {"distrito": "Huancayo Centro", "porcentaje": 20, "conteo": 96},
            ],
            "finales_felices": [
                {
                    "id": "FF-001",
                    "nombre_mascota": "Chaski",
                    "foto_antes": _imagen_semilla("chaski-antes", "Chaski - Rescate", (92, 64, 52)),
                    "foto_despues": _imagen_semilla("chaski-despues", "Chaski - Adoptado", (52, 110, 84)),
                    "historia": "Rescatado en El Tambo con desnutrición y una herida en la pata. Tras 74 días de cuidados intensivos y terapia conductual, hoy comparte hogar con una familia de Chilca.",
                    "estado": "Adoptado",
                    "costo_medico": "S/. 480.00",
                    "etiqueta_auditoria": "100% Auditado",
                    "distrito": "El Tambo",
                    "fecha": "2024-06-14",
                },
                {
                    "id": "FF-002",
                    "nombre_mascota": "Rocky",
                    "foto_antes": _imagen_semilla("rocky-antes", "Rocky - Hallazgo", (72, 72, 92)),
                    "foto_despues": _imagen_semilla("rocky-despues", "Rocky - En paso final", (64, 92, 132)),
                    "historia": "Encontrado cerca del mercado de Huancayo Centro. El tratamiento dermatológico y la socialización con otros perros permitieron su adaptación; actualmente está en etapa final de adopción.",
                    "estado": "En Paso Final",
                    "costo_medico": "S/. 320.00",
                    "etiqueta_auditoria": "Campaña Subvencionada",
                    "distrito": "Huancayo Centro",
                    "fecha": "2024-05-28",
                },
                {
                    "id": "FF-003",
                    "nombre_mascota": "Brisa",
                    "foto_antes": _imagen_semilla("brisa-antes", "Brisa - Alerta roja", (116, 62, 62)),
                    "foto_despues": _imagen_semilla("brisa-despues", "Brisa - Familia reunida", (62, 116, 102)),
                    "historia": "La alerta comunitaria difundida en El Tambo permitió localizar a Brisa a tres cuadras de su hogar. El reencuentro fue verificado por la brigada vecinal.",
                    "estado": "Familia Reunida",
                    "costo_medico": "S/. 0.00",
                    "etiqueta_auditoria": "Subvencionado",
                    "distrito": "El Tambo",
                    "fecha": "2024-04-19",
                },
            ],
        }

    def _sembrar_mascotas(self) -> None:
        huellitas = _custodio(
            "Albergue Huellitas del Mantaro",
            "Av. Circumvalación Norte 1450, El Tambo",
            "Rosa Huamán",
            42,
            "Lunes a sábado de 9:00 a 17:00",
            -12.0642,
            -75.2018,
            "+51988776655",
        )
        patitas = _custodio(
            "Patitas Wankas",
            "Jr. Gálvez 820, Chilca",
            "Elena Ccama",
            30,
            "Martes a domingo de 10:00 a 16:00",
            -12.0725,
            -75.2136,
            "+51988776611",
        )
        santuario = _custodio(
            "Santuario San Francisco",
            "Calle San Francisco 360, Huancayo Centro",
            "Hermano Víctor Ríos",
            55,
            "Todos los días de 8:00 a 18:00",
            -12.0458,
            -75.2031,
            "+51988776622",
        )
        ficha_completa = _ficha(
            "3 dosis aplicadas, refuerzo anual en curso",
            "Vacuna antirrábica vigente hasta abril 2025",
            "Esterilizado el 12/03/2024",
            "Desparasitación interna y externa al día",
        )
        self.mascotas = [
            {
                "codigo_unico": "#ADOP-2024-088",
                "nombre": "Chaski",
                "frase_corta": "El compañero que nunca se rinde",
                "especie": "Perro",
                "raza": "Mestizo andino",
                "edad_texto": "2 años",
                "edad_categoria": "Joven",
                "sexo": "Macho",
                "tamano_y_peso": "Mediano · 18 kg",
                "tamano": "Mediano",
                "pelaje": "Corto, color canela con mantilla oscura",
                "microchip": "PE-HYO-8821",
                "verificado_wankapets": True,
                "distrito": "El Tambo",
                "fecha_ingreso_adopcion": "2024-02-03",
                "evaluacion_conductual_superada": True,
                "categoria": "Adopción",
                "etiqueta": "Verificado WankaPets",
                "foto_principal": _imagen_semilla("chaski-1", "Chaski - Perfil", (92, 64, 52)),
                "galeria_fotos": [
                    _imagen_semilla("chaski-1", "Chaski - Perfil", (92, 64, 52)),
                    _imagen_semilla("chaski-2", "Chaski - Paseo", (108, 78, 58)),
                    _imagen_semilla("chaski-3", "Chaski - Albergue", (74, 96, 72)),
                ],
                "ficha_medica": ficha_completa,
                "historia_rescate": (
                    "Chaski fue encontrado el 2 de febrero de 2024 en un terreno baldío del sector Santa Rosa, "
                    "El Tambo, con signos de desnutrición y una herida superficial en la pata trasera. "
                    "La brigada comunitaria lo trasladó al Albergue Huellitas del Mantaro, donde recibió "
                    "atención veterinaria inmediata, hidratación y un plan de alimentación progresiva. "
                    "Durante tres meses trabajó en socialización con personas y otros perros. Hoy corre, "
                    "juega y espera una familia que le dé el hogar permanente que merece."
                ),
                "personalidad": _personalidad(
                    (5, "Se lleva muy bien con niños; tolera el contacto y busca caricias sin invadirlos."),
                    (4, "Convive sin conflictos con otros perros después de la adaptación guiada."),
                    ("Medio-Alto", "Disfruta de dos paseos largos al día y juegos breves con pelota."),
                    ("Aprende Rápido", "Responde a su nombre y ya domina sentarse, quedarse y caminar en correa."),
                ),
                "custodio_oficial": huellitas,
            },
            {
                "codigo_unico": "#ADOP-2024-089",
                "nombre": "Rocky",
                "frase_corta": "Un corazón grande con patas firmes",
                "especie": "Perro",
                "raza": "Labradillo",
                "edad_texto": "4 años",
                "edad_categoria": "Adulto",
                "sexo": "Macho",
                "tamano_y_peso": "Grande · 26 kg",
                "tamano": "Grande",
                "pelaje": "Corto, negro con pecho blanco",
                "microchip": "PE-HYO-8914",
                "verificado_wankapets": True,
                "distrito": "Huancayo Centro",
                "fecha_ingreso_adopcion": "2024-03-11",
                "evaluacion_conductual_superada": True,
                "categoria": "Adopción",
                "etiqueta": "Verificado WankaPets",
                "foto_principal": _imagen_semilla("rocky-1", "Rocky - Perfil", (60, 64, 76)),
                "galeria_fotos": [
                    _imagen_semilla("rocky-1", "Rocky - Perfil", (60, 64, 76)),
                    _imagen_semilla("rocky-2", "Rocky - Clinica", (76, 76, 96)),
                ],
                "ficha_medica": _ficha(
                    "Esquema completo con refuerzo en enero 2024",
                    "Vacuna antirrábica vigente hasta enero 2025",
                    "Esterilizado el 20/04/2024",
                    "Tratamiento dermatológico finalizado",
                ),
                "historia_rescate": (
                    "Rocky apareció cerca del mercado central de Huancayo Centro con problemas de piel y mucho "
                    "temor al contacto humano. El Santuario San Francisco lo acogió y, luego de un tratamiento "
                    "dermatológico subvencionado y sesiones diarias de confianza, hoy es un perro estable, "
                    "cariñoso y listo para formar parte de una familia responsable."
                ),
                "personalidad": _personalidad(
                    (4, "Paciente y cuidadoso con niños mayores de 6 años."),
                    (3, "Prefiere ser el único perro de la casa, aunque tolera encuentros supervisados."),
                    ("Medio", "Necesita paseos regulares y momentos de descanso en casa."),
                    ("Aprende Rápido", "Conoce órdenes básicas y responde bien al refuerzo positivo."),
                ),
                "custodio_oficial": santuario,
            },
            {
                "codigo_unico": "#ADOP-2024-090",
                "nombre": "Mila",
                "frase_corta": "Una gata dulce que busca su rincón",
                "especie": "Gato",
                "raza": "Criollo andino",
                "edad_texto": "1 año",
                "edad_categoria": "Joven",
                "sexo": "Hembra",
                "tamano_y_peso": "Pequeño · 3.2 kg",
                "tamano": "Pequeño",
                "pelaje": "Medio, gris jaspeado",
                "microchip": "PE-HYO-9027",
                "verificado_wankapets": True,
                "distrito": "Chilca",
                "fecha_ingreso_adopcion": "2024-04-22",
                "evaluacion_conductual_superada": True,
                "categoria": "Adopción",
                "etiqueta": "Verificado WankaPets",
                "foto_principal": _imagen_semilla("mila-1", "Mila - Perfil", (104, 104, 112)),
                "galeria_fotos": [_imagen_semilla("mila-1", "Mila - Perfil", (104, 104, 112))],
                "ficha_medica": _ficha(
                    "Esquema inicial completo",
                    "Vacuna antirrábica vigente hasta mayo 2025",
                    "Esterilizada el 30/05/2024",
                    "Desparasitación al día",
                ),
                "historia_rescate": (
                    "Mila fue rescatada de una casa en remodelación en Chilca. Su temperamento tranquilo y su "
                    "adaptación al espacio felino protegido la convirtieron en una excelente candidata para "
                    "un hogar interior con compañía estable."
                ),
                "personalidad": _personalidad(
                    (4, "Se adapta bien a hogares con niños tranquilos."),
                    (2, "Se estresa con perros; se recomienda hogar solo de gatos."),
                    ("Bajo", "Prefiere descansar en lugares altos y jugar sesiones cortas."),
                    ("Aprende Rápido", "Usa su cama y su rascador sin necesidad de corrección."),
                ),
                "custodio_oficial": patitas,
            },
            {
                "codigo_unico": "#WNK-2024-061",
                "nombre": "Brisa",
                "frase_corta": "Se busca con urgencia en El Tambo",
                "especie": "Perro",
                "raza": "Mestiza",
                "edad_texto": "3 años",
                "edad_categoria": "Adulto",
                "sexo": "Hembra",
                "tamano_y_peso": "Mediano · 14 kg",
                "tamano": "Mediano",
                "pelaje": "Corto, blanco con manchas café",
                "microchip": "PE-HYO-7745",
                "verificado_wankapets": True,
                "distrito": "El Tambo",
                "fecha_ingreso_adopcion": None,
                "evaluacion_conductual_superada": False,
                "categoria": "Perdido",
                "etiqueta": "ALERTA ROJA",
                "foto_principal": _imagen_semilla("brisa-1", "Brisa - Se busca", (124, 62, 62)),
                "galeria_fotos": [_imagen_semilla("brisa-1", "Brisa - Se busca", (124, 62, 62))],
                "ficha_medica": ficha_completa,
                "historia_rescate": "Brisa salió de casa el 14 de abril y fue vista por última vez cerca del cruce de las avenidas Circunvalación y Mariscal Castilla.",
                "personalidad": _personalidad(
                    (5, "Muy sociable con niños."),
                    (4, "Se lleva bien con otros perros."),
                    ("Medio", "Caminata diaria y juegos breves."),
                    ("Aprende Rápido", "Responde a su nombre y a la orden de venir."),
                ),
                "custodio_oficial": huellitas,
            },
            {
                "codigo_unico": "#WNK-2024-062",
                "nombre": "Tommy",
                "frase_corta": "Última vez visto en Pilcomayo",
                "especie": "Perro",
                "raza": "Mestizo",
                "edad_texto": "5 años",
                "edad_categoria": "Adulto",
                "sexo": "Macho",
                "tamano_y_peso": "Pequeño · 9 kg",
                "tamano": "Pequeño",
                "pelaje": "Corto, crema",
                "microchip": None,
                "verificado_wankapets": False,
                "distrito": "Pilcomayo",
                "fecha_ingreso_adopcion": None,
                "evaluacion_conductual_superada": False,
                "categoria": "Perdido",
                "etiqueta": "ALERTA ROJA",
                "foto_principal": _imagen_semilla("tomy-1", "Tommy - Se busca", (132, 92, 58)),
                "galeria_fotos": [_imagen_semilla("tomy-1", "Tommy - Se busca", (132, 92, 58))],
                "ficha_medica": ficha_completa,
                "historia_rescate": "Tommy desapareció durante una caminata en Pilcomayo. Tiene una cicatriz visible en el oído izquierdo.",
                "personalidad": _personalidad(
                    (4, "Sociable con niños y personas mayores."),
                    (4, "Acostumbrado a convivir con otros perros."),
                    ("Medio", "Activo en la mañana y tranquilo por la tarde."),
                    ("Aprende Rápido", "Reconoce su nombre y órdenes simples."),
                ),
                "custodio_oficial": patitas,
            },
            {
                "codigo_unico": "#HT-2024-014",
                "nombre": "Simón",
                "frase_corta": "Necesita tránsito urgente",
                "especie": "Perro",
                "raza": "Mestizo andino",
                "edad_texto": "8 meses",
                "edad_categoria": "Cachorro",
                "sexo": "Macho",
                "tamano_y_peso": "Mediano · 12 kg",
                "tamano": "Mediano",
                "pelaje": "Corto, atigrado",
                "microchip": "PE-HYO-9112",
                "verificado_wankapets": True,
                "distrito": "San Jerónimo",
                "fecha_ingreso_adopcion": "2024-06-02",
                "evaluacion_conductual_superada": True,
                "categoria": "Hogar Temporal",
                "etiqueta": "TRÁNSITO URGENTE",
                "foto_principal": _imagen_semilla("simon-1", "Simon - Hogar temporal", (96, 88, 60)),
                "galeria_fotos": [_imagen_semilla("simon-1", "Simon - Hogar temporal", (96, 88, 60))],
                "ficha_medica": ficha_completa,
                "historia_rescate": "Simón está en un albergue con aforo crítico. Busca un hogar temporal mientras se concreta su adopción definitiva.",
                "personalidad": _personalidad(
                    (5, "Juguetón y paciente con niños."),
                    (5, "Se adapta rápido a otros perros."),
                    ("Alto", "Necesita paseos frecuentes y estimulación."),
                    ("Aprende Rápido", "Aprende órdenes nuevas en pocos días."),
                ),
                "custodio_oficial": huellitas,
            },
            {
                "codigo_unico": "#HT-2024-015",
                "nombre": "Luna",
                "frase_corta": "Busca cuidado temporal por cirugía",
                "especie": "Gato",
                "raza": "Criollo",
                "edad_texto": "6 años",
                "edad_categoria": "Adulto",
                "sexo": "Hembra",
                "tamano_y_peso": "Pequeño · 3.8 kg",
                "tamano": "Pequeño",
                "pelaje": "Corto, blanco y negro",
                "microchip": None,
                "verificado_wankapets": True,
                "distrito": "Chilca",
                "fecha_ingreso_adopcion": "2024-06-10",
                "evaluacion_conductual_superada": True,
                "categoria": "Hogar Temporal",
                "etiqueta": "TRÁNSITO URGENTE",
                "foto_principal": _imagen_semilla("luna-1", "Luna - Hogar temporal", (96, 96, 108)),
                "galeria_fotos": [_imagen_semilla("luna-1", "Luna - Hogar temporal", (96, 96, 108))],
                "ficha_medica": ficha_completa,
                "historia_rescate": "Luna requiere un espacio tranquilo durante su recuperación postoperatoria y cuidados básicos por dos semanas.",
                "personalidad": _personalidad(
                    (3, "Prefiere niños calmados y respetuosos."),
                    (2, "No tolera perros; se recomienda hogar indoor."),
                    ("Bajo", "Prefiere descansar largas horas en un lugar seguro y tranquilo."),
                    ("Aprende Rápido", "Se adapta rápido a una rutina tranquila."),
                ),
                "custodio_oficial": patitas,
            },
        ]

    def _sembrar_campanias(self) -> None:
        self.campanias = [
            {
                "id": "CAM-2024-001",
                "titulo": "Campaña VANCAN Oficial · Vacunación y Desparasitación",
                "fecha": "2024-05-18",
                "dia_semana": "Sábado",
                "hora_inicio": "09:00",
                "hora_fin": "14:00",
                "distrito": "El Tambo",
                "etiquetas": ["Campaña VANCAN Oficial", "100% Gratuita", "Cupos Limitados"],
                "lugar_exacto": "Parque de la Familia, Av. Mariscal Castilla, El Tambo",
                "organizador": "Municipalidad Provincial de Huancayo y Red de Voluntarios del Valle del Mantaro",
                "costo_texto": "Gratuito / Donación voluntaria 1kg alimento",
                "requisitos": ["Mascota con correa o transportadora", "Cartilla de vacunación si la tiene", "Llegar 15 minutos antes"],
                "nota_adicional": "Se atiende por orden de llegada hasta agotar 120 dosis.",
                "tipo_accion": "AGENDAR_CITA",
                "tipo_servicio": "Vacunación y Desparasitación",
                "brigada": "Brigada Comunitaria El Tambo Norte",
                "latitud": -12.0638,
                "longitud": -75.1994,
                "cupos_disponibles": 120,
                "periodo": "Mayo - Junio 2024",
            },
            {
                "id": "CAM-2024-002",
                "titulo": "Jornada de Esterilización Quirúrgica · Patitas Wankas",
                "fecha": "2024-06-01",
                "dia_semana": "Sábado",
                "hora_inicio": "08:00",
                "hora_fin": "16:00",
                "distrito": "Chilca",
                "etiquetas": ["Esterilización Quirúrgica", "Cupos Limitados", "100% Gratuita"],
                "lugar_exacto": "Local comunal de Chilca, Jr. Gálvez 820",
                "organizador": "Patitas Wankas y Colegio Médico Veterinario de Junín",
                "costo_texto": "S/. 35.00",
                "requisitos": ["Ayuno de 12 horas para perros", "Dueño mayor de 18 años", "Confirmación WhatsApp previa"],
                "nota_adicional": "Se realizan 40 cirugías con control postoperatorio incluido.",
                "tipo_accion": "AGENDAR_CITA",
                "tipo_servicio": "Esterilización / Castración",
                "brigada": "Brigada Quirúrgica WankaPets",
                "latitud": -12.0725,
                "longitud": -75.2136,
                "cupos_disponibles": 40,
                "periodo": "Mayo - Junio 2024",
            },
            {
                "id": "CAM-2024-003",
                "titulo": "Consulta Médica Gratuita · Santuario San Francisco",
                "fecha": "2024-06-15",
                "dia_semana": "Sábado",
                "hora_inicio": "10:00",
                "hora_fin": "15:00",
                "distrito": "Huancayo Centro",
                "etiquetas": ["100% Gratuita", "Salud Dermatológica"],
                "lugar_exacto": "Calle San Francisco 360, Huancayo Centro",
                "organizador": "Santuario San Francisco y Clínicas Veterinarias Solidarias",
                "costo_texto": "Gratuito / Donación voluntaria 1kg alimento",
                "requisitos": ["Mascota en transportadora o correa", "Fotos de lesiones si aplica"],
                "nota_adicional": "Se priorizan casos de dermatitis y animales rescatados.",
                "tipo_accion": "VER_DETALLES",
                "tipo_servicio": "Consulta Médica Gratuita",
                "brigada": "Brigada Médica Huancayo Centro",
                "latitud": -12.0458,
                "longitud": -75.2031,
                "cupos_disponibles": 60,
                "periodo": "Mayo - Junio 2024",
            },
            {
                "id": "CAM-2024-004",
                "titulo": "VANCAN · Desparasitación integral en San Jerónimo",
                "fecha": "2024-05-25",
                "dia_semana": "Sábado",
                "hora_inicio": "09:30",
                "hora_fin": "13:30",
                "distrito": "San Jerónimo",
                "etiquetas": ["Campaña VANCAN Oficial", "100% Gratuita"],
                "lugar_exacto": "Plaza principal de San Jerónimo, Jr. 28 de Julio",
                "organizador": "Municipalidad Distrital de San Jerónimo y WankaPets",
                "costo_texto": "Gratuito / Donación voluntaria 1kg alimento",
                "requisitos": ["Mascota con correa", "Cartilla si la tiene"],
                "nota_adicional": "Incluye desparasitación interna y externa.",
                "tipo_accion": "VER_DETALLES",
                "tipo_servicio": "Vacunación y Desparasitación",
                "brigada": "Brigada Comunitaria San Jerónimo",
                "latitud": -12.0344,
                "longitud": -75.1936,
                "cupos_disponibles": 90,
                "periodo": "Mayo - Junio 2024",
            },
            {
                "id": "CAM-2024-005",
                "titulo": "Esterilización solidaria · Albergue Huellitas del Mantaro",
                "fecha": "2024-06-22",
                "dia_semana": "Sábado",
                "hora_inicio": "08:30",
                "hora_fin": "15:30",
                "distrito": "Pilcomayo",
                "etiquetas": ["Esterilización Quirúrgica", "Campaña Subvencionada", "Cupos Limitados"],
                "lugar_exacto": "Av. Circumvalación Norte 1450, El Tambo",
                "organizador": "Albergue Huellitas del Mantaro y estudiantes de veterinaria",
                "costo_texto": "S/. 35.00",
                "requisitos": ["Ayuno de 12 horas", "Registro previo de la mascota"],
                "nota_adicional": "Se requiere voluntariado de sujeción durante toda la jornada.",
                "tipo_accion": "POSTULAR_VOLUNTARIO",
                "tipo_servicio": "Esterilización / Castración",
                "brigada": "Brigada de Estudiantes de Veterinaria",
                "latitud": -12.0642,
                "longitud": -75.2018,
                "cupos_disponibles": 25,
                "periodo": "Mayo - Junio 2024",
            },
            {
                "id": "CAM-2024-006",
                "titulo": "Triage callejero y consulta gratuita · Chilca",
                "fecha": "2024-06-29",
                "dia_semana": "Sábado",
                "hora_inicio": "10:00",
                "hora_fin": "16:00",
                "distrito": "Chilca",
                "etiquetas": ["100% Gratuita", "Salud Dermatológica"],
                "lugar_exacto": "Parque recreativo de Chilca, Av. principal",
                "organizador": "Clínicas Veterinarias Solidarias y Red de Voluntarios del Valle del Mantaro",
                "costo_texto": "Gratuito / Donación voluntaria 1kg alimento",
                "requisitos": ["Punto de encuentro 9:45 a.m.", "Chaleco de voluntariado"],
                "nota_adicional": "Se convoca a estudiantes y voluntarios de sujeción.",
                "tipo_accion": "POSTULAR_VOLUNTARIO",
                "tipo_servicio": "Consulta Médica Gratuita",
                "brigada": "Brigada Callejera Chilca",
                "latitud": -12.0752,
                "longitud": -75.2158,
                "cupos_disponibles": 35,
                "periodo": "Mayo - Junio 2024",
            },
        ]

    def _sembrar_albergues(self) -> None:
        self.albergues = [
            {
                "id": "ALB-001",
                "nombre": "Albergue Huellitas del Mantaro",
                "ruc_registro": "Reg. Municipal #2023-042",
                "distrito": "El Tambo",
                "direccion": "Av. Circumvalación Norte 1450, El Tambo",
                "coordinadora": "Rosa Huamán",
                "anio_fundacion": 2023,
                "mision": "Rescatar, rehabilitar y encontrar hogares responsables para animales en situación de vulnerabilidad del Valle del Mantaro.",
                "estado_alerta": "Nivel Crítico",
                "animales_actuales": 42,
                "capacidad_maxima": 45,
                "porcentaje_ocupacion": 93,
                "cupos_reservados_emergencias": 3,
                "foto_principal": _imagen_semilla("huellitas-1", "Huellitas del Mantaro", (64, 104, 88)),
                "telefono_whatsapp": "+51988776655",
                "infraestructura": [
                    {"area": "Patio de Socializaci\u00f3n", "titulo": "Patio de Socializaci\u00f3n", "descripcion": "Área techada parcialmente para paseos y convivencia supervisada.", "foto": _imagen_semilla("infra-1", "Patio de Socializacion", (84, 120, 92))},
                    {"area": "Clínica & Cuarentena", "titulo": "Clínica & Cuarentena", "descripcion": "Consultorio y sala de aislamiento para ingresos y tratamientos iniciales.", "foto": _imagen_semilla("infra-2", "Clinica y Cuarentena", (92, 110, 132))},
                    {"area": "Descanso Techado con Mantas", "titulo": "Descanso Techado con Mantas", "descripcion": "Camas, mantas y calefacción para la recuperación de animales convalecientes.", "foto": _imagen_semilla("infra-3", "Descanso Techado", (124, 100, 78))},
                    {"area": "Espacio Felino Protegido", "titulo": "Espacio Felino Protegido", "descripcion": "Modulos separados, rascadores y zonas altas para gatos en adaptación.", "foto": _imagen_semilla("infra-4", "Espacio Felino", (112, 96, 124))},
                ],
                "necesidades_del_mes": [
                    {"categoria": "Alimento Balanceado", "urgencia": "Crítica", "detalle": "45 kg mensuales para perros adultos y 12 kg para cachorros."},
                    {"categoria": "Medicinas Veterinarias", "urgencia": "Alta", "detalle": "Antibióticos, antibiograma, sueros y material de curación."},
                    {"categoria": "Abrigo & Limpieza", "urgencia": "Media", "detalle": "Mantas, detergente, escobas y guantes de nitrilo."},
                ],
                "puntos_acopio": [
                    {"direccion": "Av. Circumvalación Norte 1450, El Tambo", "horarios": "Lunes a sábado de 9:00 a 17:00", "contacto": "+51988776655"},
                    {"direccion": "Jr. Puno 540, Huancayo Centro", "horarios": "Martes y jueves de 10:00 a 16:00", "contacto": "+51988776633"},
                ],
                "latitud": -12.0642,
                "longitud": -75.2018,
                "horario_visitas": "Lunes a sábado de 9:00 a 17:00",
                "horario_voluntariado": "Sábados de 8:00 a 13:00",
                "balance_mensual_auditado": {
                    "periodo": "Mayo 2024",
                    "ingresos_soles": 7850.0,
                    "gastos_soles": 9120.0,
                    "saldo_soles": -1270.0,
                    "moneda": "PEN",
                    "garantia": "Garantía WankaPets",
                    "auditado_por": "Red de Transparencia WankaPets",
                    "actualizado_en": "2024-05-31",
                },
            },
            {
                "id": "ALB-002",
                "nombre": "Patitas Wankas",
                "ruc_registro": "Reg. Municipal #2022-118",
                "distrito": "Chilca",
                "direccion": "Jr. Gálvez 820, Chilca",
                "coordinadora": "Elena Ccama",
                "anio_fundacion": 2022,
                "mision": "Brindar refugio temporal, esterilización y adopción responsable en el sur del Valle del Mantaro.",
                "estado_alerta": "Alerta Médica",
                "animales_actuales": 28,
                "capacidad_maxima": 40,
                "porcentaje_ocupacion": 70,
                "cupos_reservados_emergencias": 6,
                "foto_principal": _imagen_semilla("patitas-1", "Patitas Wankas", (96, 84, 112)),
                "telefono_whatsapp": "+51988776611",
                "infraestructura": [
                    {"area": "Patio de Socializaci\u00f3n", "titulo": "Patio de Socializaci\u00f3n", "descripcion": "Espacio abierto para entrenamiento y socialización.", "foto": _imagen_semilla("patitas-infra-1", "Patio Patitas", (84, 120, 92))},
                    {"area": "Clínica & Cuarentena", "titulo": "Clínica & Cuarentena", "descripcion": "Sala de cuidados postoperatorios y cuarentena.", "foto": _imagen_semilla("patitas-infra-2", "Clinica Patitas", (92, 110, 132))},
                    {"area": "Descanso Techado con Mantas", "titulo": "Descanso Techado con Mantas", "descripcion": "Zona de descanso con mantas lavables.", "foto": _imagen_semilla("patitas-infra-3", "Descanso Patitas", (124, 100, 78))},
                    {"area": "Espacio Felino Protegido", "titulo": "Espacio Felino Protegido", "descripcion": "Área separada para gatos en observación.", "foto": _imagen_semilla("patitas-infra-4", "Felino Patitas", (112, 96, 124))},
                ],
                "necesidades_del_mes": [
                    {"categoria": "Alimento Balanceado", "urgencia": "Alta", "detalle": "30 kg mensuales."},
                    {"categoria": "Medicinas Veterinarias", "urgencia": "Crítica", "detalle": "Insulinas y antibióticos para casos crónicos."},
                    {"categoria": "Abrigo & Limpieza", "urgencia": "Media", "detalle": "Mantas y jabón hipoalergénico."},
                ],
                "puntos_acopio": [
                    {"direccion": "Jr. Gálvez 820, Chilca", "horarios": "Martes a domingo de 10:00 a 16:00", "contacto": "+51988776611"},
                ],
                "latitud": -12.0725,
                "longitud": -75.2136,
                "horario_visitas": "Martes a domingo de 10:00 a 16:00",
                "horario_voluntariado": "Domingos de 9:00 a 14:00",
                "balance_mensual_auditado": {
                    "periodo": "Mayo 2024",
                    "ingresos_soles": 5200.0,
                    "gastos_soles": 4980.0,
                    "saldo_soles": 220.0,
                    "moneda": "PEN",
                    "garantia": "Garantía WankaPets",
                    "auditado_por": "Red de Transparencia WankaPets",
                    "actualizado_en": "2024-05-31",
                },
            },
            {
                "id": "ALB-003",
                "nombre": "Santuario San Francisco",
                "ruc_registro": "Reg. Municipal #2021-076",
                "distrito": "Huancayo Centro",
                "direccion": "Calle San Francisco 360, Huancayo Centro",
                "coordinadora": "Hermano Víctor Ríos",
                "anio_fundacion": 2021,
                "mision": "Refugio de animales con discapacidad y cuidados paliativos, con enfoque en salud preventiva y adopción responsable.",
                "estado_alerta": "Espacio Disponible",
                "animales_actuales": 55,
                "capacidad_maxima": 80,
                "porcentaje_ocupacion": 69,
                "cupos_reservados_emergencias": 10,
                "foto_principal": _imagen_semilla("santuario-1", "Santuario San Francisco", (108, 92, 64)),
                "telefono_whatsapp": "+51988776622",
                "infraestructura": [
                    {"area": "Patio de Socializaci\u00f3n", "titulo": "Patio de Socializaci\u00f3n", "descripcion": "Patio amplio con sombra y bebederos.", "foto": _imagen_semilla("santuario-infra-1", "Patio Santuario", (84, 120, 92))},
                    {"area": "Clínica & Cuarentena", "titulo": "Clínica & Cuarentena", "descripcion": "Consultorio con rayos X y ecografía canina.", "foto": _imagen_semilla("santuario-infra-2", "Clinica Santuario", (92, 110, 132))},
                    {"area": "Descanso Techado con Mantas", "titulo": "Descanso Techado con Mantas", "descripcion": "Cuartos individuales para animales con movilidad reducida.", "foto": _imagen_semilla("santuario-infra-3", "Descanso Santuario", (124, 100, 78))},
                    {"area": "Espacio Felino Protegido", "titulo": "Espacio Felino Protegido", "descripcion": "Modulos climatizados para gatos senior.", "foto": _imagen_semilla("santuario-infra-4", "Felino Santuario", (112, 96, 124))},
                ],
                "necesidades_del_mes": [
                    {"categoria": "Alimento Balanceado", "urgencia": "Media", "detalle": "20 kg de alimento senior."},
                    {"categoria": "Medicinas Veterinarias", "urgencia": "Alta", "detalle": "Analgésicos y suplementos articulares."},
                    {"categoria": "Abrigo & Limpieza", "urgencia": "Alta", "detalle": "Colchonetas ortopédicas y desinfectante."},
                ],
                "puntos_acopio": [
                    {"direccion": "Calle San Francisco 360, Huancayo Centro", "horarios": "Todos los días de 8:00 a 18:00", "contacto": "+51988776622"},
                ],
                "latitud": -12.0458,
                "longitud": -75.2031,
                "horario_visitas": "Todos los días de 8:00 a 18:00",
                "horario_voluntariado": "Sábados y domingos de 8:00 a 14:00",
                "balance_mensual_auditado": {
                    "periodo": "Mayo 2024",
                    "ingresos_soles": 9300.0,
                    "gastos_soles": 8100.0,
                    "saldo_soles": 1200.0,
                    "moneda": "PEN",
                    "garantia": "Garantía WankaPets",
                    "auditado_por": "Red de Transparencia WankaPets",
                    "actualizado_en": "2024-05-31",
                },
            },
        ]

    def obtener_usuario_por_correo(self, correo: str) -> dict | None:
        return self.usuarios.get(correo.strip().lower())

    def guardar_usuario(self, usuario: dict) -> None:
        self.usuarios[usuario["correo_electronico"].lower()] = usuario

    def listar_mascotas(self) -> list[dict]:
        return deepcopy(self.mascotas)

    def mascota_por_codigo(self, codigo: str) -> dict | None:
        for mascota in self.mascotas:
            if mascota["codigo_unico"].lower() == codigo.strip().lower():
                return deepcopy(mascota)
        return None

    def guardar_alerta(self, alerta: dict) -> None:
        self.alertas[alerta["codigo_expediente"]] = deepcopy(alerta)

    def listar_alertas(self) -> list[dict]:
        return deepcopy(list(self.alertas.values()))

    def alerta_por_codigo(self, codigo: str) -> dict | None:
        return deepcopy(self.alertas.get(codigo.strip().upper()))

    def listar_campanias(self) -> list[dict]:
        return deepcopy(self.campanias)

    def campania_por_id(self, campania_id: str) -> dict | None:
        for campania in self.campanias:
            if campania["id"].lower() == campania_id.strip().lower():
                return deepcopy(campania)
        return None

    def guardar_campania(self, campania: dict) -> None:
        self.campanias.append(deepcopy(campania))

    def guardar_solicitud_adopcion(self, solicitud: dict) -> None:
        self.solicitudes_adopcion[solicitud["codigo_solicitud"]] = deepcopy(solicitud)

    def guardar_solicitud_hogar(self, solicitud: dict) -> None:
        self.solicitudes_hogar[solicitud["codigo_solicitud"]] = deepcopy(solicitud)

    def guardar_cita(self, cita: dict) -> None:
        self.citas[cita["codigo_cita"]] = deepcopy(cita)

    def guardar_voluntario(self, voluntario: dict) -> None:
        self.voluntarios[voluntario["codigo_postulacion"]] = deepcopy(voluntario)

    def listar_albergues(self) -> list[dict]:
        return deepcopy(self.albergues)

    def albergue_por_id(self, albergue_id: str) -> dict | None:
        for albergue in self.albergues:
            if albergue["id"].lower() == albergue_id.strip().lower():
                return deepcopy(albergue)
        return None

    def registrar_donacion(self, donacion: dict) -> None:
        self.donaciones[donacion["codigo_donacion"]] = deepcopy(donacion)
        for albergue in self.albergues:
            if albergue["id"] == donacion["albergue_id"]:
                balance = albergue["balance_mensual_auditado"]
                balance["ingresos_soles"] += donacion["monto"]
                balance["saldo_soles"] += donacion["monto"]
                balance["actualizado_en"] = datetime.now(timezone.utc).date().isoformat()
                break

    def registrar_voluntario(self, voluntario: dict) -> None:
        self.guardar_voluntario(voluntario)

    def registrar_cita(self, cita: dict) -> None:
        self.guardar_cita(cita)
        for campania in self.campanias:
            if campania["id"] == cita["campania_id"]:
                campania["cupos_disponibles"] -= cita["cantidad_mascotas"]
                break

    def datos_config_publica(self) -> dict:
        return deepcopy(self.config_publica)

    def datos_impacto(self) -> dict:
        return deepcopy(self.impacto)

    def datos_notificacion(self, distrito: str) -> dict:
        return deepcopy(self.notificaciones_distrito.get(distrito, {"veterinarias": 0, "brigadas": 0}))


store = MemoryStore()
