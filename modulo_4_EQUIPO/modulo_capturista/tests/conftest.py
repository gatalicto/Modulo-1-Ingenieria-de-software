"""Configuración de pruebas: SQLite en memoria y almacenamiento temporal.

Las variables se definen antes de importar la aplicación porque la
configuración se lee al iniciar.
"""

import os
import tempfile

os.environ["DATABASE_URL"] = "sqlite://"
os.environ["AUTH_MODO"] = "desarrollo"
os.environ["JWT_SECRETO"] = "secreto-de-pruebas"
os.environ["ALMACEN_DIR"] = tempfile.mkdtemp(prefix="almacen_eq04_")
os.environ["PLANTILLAS_URL"] = ""

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.catalogo import tipos_de_migracion  # noqa: E402
from app.database import Base, get_db  # noqa: E402
from app.main import app  # noqa: E402
from app.models import AsignacionCaso, Caso, TipoEntidad, Usuario  # noqa: E402

CAPTURISTA = {"X-Id-Usuario": "2", "X-Rol": "CAPTURISTA"}
OTRO_CAPTURISTA = {"X-Id-Usuario": "3", "X-Rol": "CAPTURISTA"}
INVESTIGADOR = {"X-Id-Usuario": "4", "X-Rol": "INVESTIGADOR"}
SERVICIO = {"X-Id-Usuario": "9", "X-Rol": "SERVICIO"}


@pytest.fixture()
def sesion_bd():
    engine = create_engine(
        "sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool
    )
    Base.metadata.create_all(bind=engine)
    Sesion = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    with Sesion() as db:
        for tipo in tipos_de_migracion():
            db.add(TipoEntidad(**tipo, activo=True))
        for id_usuario in (1, 2, 3, 4, 9):
            db.add(Usuario(id_usuario=id_usuario))
        casos = [
            (
                "UDINT-2026-0001",
                "Fraude con boletos falsos",
                "EN INVESTIGACION",
                [2, 4],
            ),
            ("UDINT-2026-0002", "Suplantación de tienda", "ABIERTO", [2]),
            ("UDINT-2026-0003", "Caso de otro capturista", "ABIERTO", [3]),
            ("UDINT-2026-0004", "Caso cerrado", "CERRADO", [2]),
        ]
        for numero, titulo, estatus, usuarios in casos:
            caso = Caso(
                numero_caso=numero,
                titulo=titulo,
                descripcion="Caso ficticio",
                categoria_delito="Fraude Informático",
                prioridad="ALTA",
                estatus=estatus,
                id_usuario_creador=1,
            )
            db.add(caso)
            db.flush()
            for id_usuario in usuarios:
                db.add(
                    AsignacionCaso(
                        id_caso=caso.id_caso,
                        id_usuario=id_usuario,
                        rol_en_caso="INVESTIGADOR" if id_usuario == 4 else "CAPTURISTA",
                        id_usuario_asigno=1,
                        activo=True,
                    )
                )
        db.commit()
    yield Sesion
    engine.dispose()


@pytest.fixture()
def cliente(sesion_bd):
    def _get_db():
        db = sesion_bd()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = _get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def datos_evidencia(clave="CORREO", atributos=None, **extra):
    datos = {
        "clave_tipo": clave,
        "atributos": atributos or {"correo": "ventas@boletos-ficticios.example"},
        "fuente": "Biografía del perfil de la red social",
        "herramienta": "Holehe",
        "fecha_obtencion": "2026-11-20T10:30:00Z",
    }
    datos.update(extra)
    return datos


@pytest.fixture()
def crear(cliente):
    """Crea una evidencia en el caso 1 como capturista y devuelve su id."""

    def _crear(clave="CORREO", atributos=None, caso=1, **extra):
        r = cliente.post(
            f"/api/v1/capturista/casos/{caso}/evidencias",
            json=datos_evidencia(clave, atributos, **extra),
            headers=CAPTURISTA,
        )
        assert r.status_code == 201, r.text
        return r.json()["data"]["id_evidencia"]

    return _crear
