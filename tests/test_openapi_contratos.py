RUTAS_ESPERADAS = {
    "/api/auth/registro",
    "/api/auth/login",
    "/api/auth/google",
    "/api/auth/recuperar-password",
    "/api/auth/validar-reniec/{dni}",
    "/api/mascotas/metricas-hero",
    "/api/mascotas/reportes-perdidos",
    "/api/mascotas/hogares-temporales",
    "/api/mascotas/catalogo",
    "/api/mascotas/solicitudes/hogar-temporal",
    "/api/mascotas/{codigo}",
    "/api/mascotas/{codigo}/solicitar-adopcion",
    "/api/mascotas/{codigo}/compartir",
    "/api/alertas/vista-previa",
    "/api/alertas",
    "/api/alertas/{codigo}",
    "/api/alertas/{codigo}/afiche",
    "/api/alertas/{codigo}/enlace-grupos",
    "/api/campanias",
    "/api/campanias/registrar",
    "/api/campanias/{campania_id}",
    "/api/campanias/{campania_id}/citas",
    "/api/campanias/{campania_id}/voluntarios",
    "/api/observatorio/impacto",
    "/api/albergues",
    "/api/albergues/donaciones",
    "/api/albergues/{albergue_id}",
    "/api/config/publica",
}


def test_openapi_expone_todas_las_rutas_del_contrato(client):
    respuesta = client.get("/openapi.json")
    assert respuesta.status_code == 200
    rutas = set(respuesta.json()["paths"].keys())
    faltantes = RUTAS_ESPERADAS - rutas
    assert not faltantes, f"Rutas faltantes: {sorted(faltantes)}"
