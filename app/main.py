from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.core.config import settings
from app.routers import alertas, albergues, campanias, config_publica, impacto, mascotas, auth


app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description="Backend Fase 1 - Red cívica de protección, adopción responsable, rescate y salud preventiva animal en Huancayo y el Valle del Mantaro",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(mascotas.router, prefix=settings.API_PREFIX)
app.include_router(alertas.router, prefix=settings.API_PREFIX)
app.include_router(campanias.router, prefix=settings.API_PREFIX)
app.include_router(impacto.router, prefix=settings.API_PREFIX)
app.include_router(albergues.router, prefix=settings.API_PREFIX)
app.include_router(config_publica.router, prefix=settings.API_PREFIX)

app.mount("/uploads", StaticFiles(directory=str(settings.UPLOAD_DIR)), name="uploads")
