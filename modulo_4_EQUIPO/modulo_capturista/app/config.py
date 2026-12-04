"""Configuración del Módulo Capturista leída de variables de entorno (.env)."""

import os
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()


def _lista(valor: str) -> list[str]:
    return [v.strip() for v in valor.split(",") if v.strip()]


@dataclass
class Configuracion:
    database_url: str = field(
        default_factory=lambda: os.getenv(
            "DATABASE_URL",
            "postgresql+psycopg://postgres:postgres@localhost:5432/udint_db",
        )
    )
    almacen_dir: Path = field(
        default_factory=lambda: Path(os.getenv("ALMACEN_DIR", "./almacen_evidencias"))
    )
    max_archivo_mb: int = field(
        default_factory=lambda: int(os.getenv("MAX_ARCHIVO_MB", "20"))
    )
    auth_modo: str = field(
        default_factory=lambda: os.getenv("AUTH_MODO", "desarrollo").lower()
    )
    jwt_secreto: str = field(default_factory=lambda: os.getenv("JWT_SECRETO", ""))
    plantillas_url: str = field(
        default_factory=lambda: os.getenv("PLANTILLAS_URL", "").strip()
    )
    cors_origenes: list[str] = field(
        default_factory=lambda: _lista(
            os.getenv("CORS_ORIGENES", "http://localhost:5173")
        )
    )

    @property
    def max_archivo_bytes(self) -> int:
        return self.max_archivo_mb * 1024 * 1024


config = Configuracion()
