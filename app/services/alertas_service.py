from pathlib import Path
from urllib.parse import quote
import io

from fastapi import HTTPException, status
from PIL import Image, ImageDraw, ImageFont, ImageOps
import qrcode

from app.core.config import settings
from app.repositories.memory_store import store
from app.schemas.alertas import (
    AlertaResponse,
    DescargaAficheResponse,
    EnlaceGrupoResponse,
    ReporteAlertaData,
    VistaPreviaResponse,
)
from app.schemas.common import url_publica


_MOTIVOS = {
    "PERDIDA": {
        "etiqueta": "ALERTA ROJA",
        "banner": "ALERTA HUANCAYO: SE BUSCA",
        "color": (178, 34, 34),
    },
    "HALLAZGO": {
        "etiqueta": "HALLAZGO",
        "banner": "ANIMAL ENCONTRADO / A SALVO",
        "color": (34, 128, 86),
    },
    "HOGAR_TEMPORAL": {
        "etiqueta": "APOYO",
        "banner": "HOGAR TEMPORAL URGENTE",
        "color": (198, 120, 24),
    },
}


def _font(size: int):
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


def _guardar(nombre: str, contenido: bytes) -> tuple[Path, str]:
    ruta = settings.UPLOAD_DIR / nombre
    ruta.write_bytes(contenido)
    return ruta, f"/uploads/{nombre}"


def _nombre_archivo(codigo: str) -> str:
    return codigo.replace("#", "").replace("-", "_")


def _envolver(dibujo: ImageDraw.ImageDraw, texto: str, fuente: ImageFont.FreeTypeFont, ancho: int) -> list[str]:
    lineas: list[str] = []
    linea_actual = ""
    for palabra in texto.split():
        candidata = f"{linea_actual} {palabra}".strip()
        caja = dibujo.textbbox((0, 0), candidata, font=fuente)
        if caja[2] - caja[0] <= ancho or not linea_actual:
            linea_actual = candidata
        else:
            lineas.append(linea_actual)
            linea_actual = palabra
    if linea_actual:
        lineas.append(linea_actual)
    return lineas


def _texto_afiche(data: ReporteAlertaData, banner: str, codigo: str) -> str:
    return (
        f"{banner}\n"
        f"{data.nombre_animal} · {data.especie} · {data.raza_o_tipo}\n"
        f"{data.distrito} · {data.referencia_cruce_calles}\n"
        f"Señas: {data.senas_particulares}\n"
        f"Expediente {codigo} · WankaPets Huancayo"
    )


def vista_previa(data: ReporteAlertaData) -> VistaPreviaResponse:
    motivo = _MOTIVOS[data.motivo_reporte]
    return VistaPreviaResponse(
        etiqueta=motivo["etiqueta"],
        banner_afiche=motivo["banner"],
        titulo_afiche=f"*{data.nombre_animal}* · {data.especie} · {data.distrito}",
        texto_afiche=_texto_afiche(data, motivo["banner"], "#WNK-2024-000"),
        distrito=data.distrito,
        radio_busqueda_km=data.radio_busqueda_km,
        listo_para_publicar=True,
    )


def _generar_afiche(
    data: ReporteAlertaData,
    codigo_expediente: str,
    codigo_afiche: str,
    ruta_foto: Path,
    ruta_qr: Path,
) -> str:
    motivo = _MOTIVOS[data.motivo_reporte]
    imagen = Image.new("RGB", (900, 1200), (248, 249, 251))
    dibujo = ImageDraw.Draw(imagen)
    dibujo.rectangle((0, 0, 900, 210), fill=motivo["color"])
    fuente_pequena = _font(24)
    fuente_titulo = _font(42)
    fuente_normal = _font(27)
    fuente_seccion = _font(31)
    dibujo.text((40, 24), "WankaPets Huancayo · Red Cívica del Valle del Mantaro", fill=(255, 255, 255), font=fuente_pequena)
    dibujo.text((40, 76), motivo["banner"], fill=(255, 255, 255), font=fuente_titulo)
    dibujo.text((40, 150), f"{motivo['etiqueta']}  |  Expediente {codigo_expediente}  |  Afiche {codigo_afiche}", fill=(255, 255, 255), font=fuente_pequena)

    with Image.open(ruta_foto) as foto_original:
        foto = ImageOps.fit(foto_original.convert("RGB"), (820, 420))
    imagen.paste(foto, (40, 235))

    y = 680
    dibujo.text((40, y), f"{data.nombre_animal} · {data.especie} · {data.raza_o_tipo}", fill=(20, 36, 56), font=fuente_seccion)
    y += 48
    dibujo.text((40, y), f"Sexo: {data.sexo}   Tamaño: {data.tamano}   Edad/hora: {data.fecha_hora_aproximada.strftime('%d/%m/%Y %H:%M')}", fill=(50, 64, 78), font=fuente_normal)
    y += 44
    dibujo.text((40, y), f"Distrito: {data.distrito}   Radio: {data.radio_busqueda_km} km", fill=(50, 64, 78), font=fuente_normal)
    y += 44
    dibujo.text((40, y), f"Referencia: {data.referencia_cruce_calles}", fill=(50, 64, 78), font=fuente_normal)
    y += 44
    dibujo.text((40, y), "Señas particulares:", fill=(50, 64, 78), font=fuente_normal)
    y += 38
    for linea in _envolver(dibujo, data.senas_particulares, fuente_normal, 800)[:3]:
        dibujo.text((40, y), linea, fill=(30, 44, 58), font=fuente_normal)
        y += 36

    y = max(y + 20, 990)
    dibujo.rectangle((20, y - 10, 880, 1170), fill=(232, 238, 244))
    dibujo.text((40, y), "CONTACTO DIRECTO", fill=(20, 36, 56), font=fuente_seccion)
    y += 44
    dibujo.text((40, y), f"Nombre: {data.nombre_contacto}", fill=(40, 54, 68), font=fuente_normal)
    y += 38
    telefono = data.telefono_whatsapp if data.mantener_numero_visible else "Teléfono reservado · contacto vía WankaPets"
    dibujo.text((40, y), f"WhatsApp: {telefono}", fill=(40, 54, 68), font=fuente_normal)
    y += 38
    dibujo.text((40, y), f"Correo: {data.correo_electronico}", fill=(40, 54, 68), font=fuente_normal)

    with Image.open(ruta_qr) as qr_image:
        qr = qr_image.convert("RGB").resize((130, 130))
    imagen.paste(qr, (730, y - 10))
    dibujo.text((40, 1132), "Escanea el QR para ver la ficha y compartir en grupos de WhatsApp", fill=(70, 82, 94), font=fuente_pequena)

    _, url_afiche = _guardar(
        f"afiche_{_nombre_archivo(codigo_expediente)}.png",
        _imagen_a_bytes(imagen),
    )
    return url_afiche


def _imagen_a_bytes(imagen: Image.Image) -> bytes:
    buffer = io.BytesIO()
    imagen.save(buffer, format="PNG")
    return buffer.getvalue()


def publicar(data: ReporteAlertaData, contenido_foto: bytes, nombre_archivo: str) -> AlertaResponse:
    codigo_expediente = store.next_code("ALERTA")
    codigo_afiche = store.next_code("AFICHE")
    sufijo = Path(nombre_archivo or "").suffix.lower()
    if sufijo not in {".png", ".jpg", ".jpeg", ".webp"}:
        sufijo = ".png"
    nombre_foto = f"foto_{_nombre_archivo(codigo_expediente)}{sufijo}"
    ruta_foto, url_foto = _guardar(nombre_foto, contenido_foto)

    url_expediente = url_publica(f"/api/alertas/{quote(codigo_expediente, safe='')}")
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=8, border=2)
    qr.add_data(url_expediente)
    qr.make(fit=True)
    imagen_qr = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    buffer_qr = io.BytesIO()
    imagen_qr.save(buffer_qr, format="PNG")
    ruta_qr, url_qr = _guardar(f"qr_{_nombre_archivo(codigo_expediente)}.png", buffer_qr.getvalue())

    motivo = _MOTIVOS[data.motivo_reporte]
    url_afiche = _generar_afiche(data, codigo_expediente, codigo_afiche, ruta_foto, ruta_qr)
    conteos = store.datos_notificacion(data.distrito)
    notificacion = (
        f"Notificado a {conteos['veterinarias']} veterinarias y {conteos['brigadas']} "
        f"brigadas comunitarias en {data.distrito}"
    )
    mensaje = f"Ayuda a difundir esta alerta {motivo['etiqueta']}: {url_expediente}"
    enlace_grupos = f"https://wa.me/?text={quote(mensaje, safe='')}"

    alerta = {
        **data.model_dump(mode="json"),
        "codigo_expediente": codigo_expediente,
        "codigo_afiche": codigo_afiche,
        "etiqueta": motivo["etiqueta"],
        "banner_afiche": motivo["banner"],
        "estado": "Activa",
        "foto_url": url_foto,
        "afiche_url": url_afiche,
        "qr_url": url_qr,
        "enlace_difusion_whatsapp": enlace_grupos,
        "notificacion": notificacion,
        "veterinarias_notificadas": conteos["veterinarias"],
        "brigadas_notificadas": conteos["brigadas"],
        "creado_en": data.fecha_hora_aproximada,
    }
    store.guardar_alerta(alerta)
    return AlertaResponse.model_validate(alerta)


def listar_alertas() -> list[AlertaResponse]:
    return [AlertaResponse.model_validate(alerta) for alerta in store.listar_alertas()]


def obtener_alerta(codigo: str) -> AlertaResponse:
    alerta = store.alerta_por_codigo(codigo)
    if not alerta:
        raise HTTPException(status_code=404, detail="Expediente de alerta no encontrado")
    return AlertaResponse.model_validate(alerta)


def descargar_afiche(codigo: str) -> DescargaAficheResponse:
    alerta = obtener_alerta(codigo)
    nombre_archivo = Path(alerta.afiche_url).name
    ruta = settings.UPLOAD_DIR / nombre_archivo
    if not ruta.exists():
        raise HTTPException(status_code=404, detail="Afiche no disponible")
    return DescargaAficheResponse(
        codigo_expediente=alerta.codigo_expediente,
        codigo_afiche=alerta.codigo_afiche,
        nombre_archivo=nombre_archivo,
        url_descarga=alerta.afiche_url,
        url_qr=alerta.qr_url,
    )


def enlace_grupos(codigo: str) -> EnlaceGrupoResponse:
    alerta = obtener_alerta(codigo)
    url_expediente = url_publica(f"/api/alertas/{quote(alerta.codigo_expediente, safe='')}")
    return EnlaceGrupoResponse(
        codigo_expediente=alerta.codigo_expediente,
        enlace_difusion_whatsapp=alerta.enlace_difusion_whatsapp,
        mensaje=f"{alerta.banner_afiche} · {alerta.nombre_animal} en {alerta.distrito}. Ayúdanos a difundir.",
        url_expediente=url_expediente,
    )
