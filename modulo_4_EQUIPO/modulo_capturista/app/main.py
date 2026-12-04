from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import config
from app.respuestas import registrar_manejadores
from app.routers import archivos, casos_asignados, evidencias, integracion, relaciones

app = FastAPI(
    title="UDINT - Módulo Capturista: casos asignados y evidencia (Equipo 4)",
    version="1.0.0",
    description=(
        "Captura estructurada y trazable de evidencia OSINT: casos asignados, "
        "entidades por tipo, archivos con SHA-256, cadena de custodia, "
        "relaciones, etiquetas y búsqueda. Provee la API de evidencia a los "
        "Equipos 3, 5, 7, 8, 9 y 10."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=config.cors_origenes,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Authorization", "Content-Type", "X-Id-Usuario", "X-Rol"],
    expose_headers=["X-Hash-SHA256", "Content-Disposition"],
)

registrar_manejadores(app)
app.include_router(casos_asignados.router)
app.include_router(evidencias.router)
app.include_router(archivos.router)
app.include_router(relaciones.router)
app.include_router(integracion.router)


@app.get("/health", tags=["Sistema"])
def health_check():
    return {"status": "ok", "modulo": "capturista-evidencia-eq04"}
