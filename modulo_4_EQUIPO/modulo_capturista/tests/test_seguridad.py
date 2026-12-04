"""RNF de seguridad: sesión válida y rol validado en el backend."""

import time

from app.seguridad import crear_jwt
from tests.conftest import CAPTURISTA, INVESTIGADOR, OTRO_CAPTURISTA, datos_evidencia

URL_CASOS = "/api/v1/capturista/casos-asignados"


def test_sin_sesion_responde_401(cliente):
    r = cliente.get(URL_CASOS)
    assert r.status_code == 401
    assert r.json() == {
        "ok": False,
        "data": None,
        "mensaje": "Se requiere una sesión válida",
    }


def test_rol_desconocido_responde_403(cliente):
    r = cliente.get(URL_CASOS, headers={"X-Id-Usuario": "2", "X-Rol": "HACKER"})
    assert r.status_code == 403


def test_jwt_valido_es_aceptado(cliente):
    token = crear_jwt(
        {"id_usuario": 2, "rol": "CAPTURISTA", "exp": time.time() + 60},
        "secreto-de-pruebas",
    )
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert len(r.json()["data"]) == 3


def test_jwt_con_firma_incorrecta_es_rechazado(cliente):
    token = crear_jwt({"id_usuario": 2, "rol": "CAPTURISTA"}, "otro-secreto")
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_jwt_expirado_es_rechazado(cliente):
    token = crear_jwt(
        {"id_usuario": 2, "rol": "CAPTURISTA", "exp": time.time() - 10},
        "secreto-de-pruebas",
    )
    r = cliente.get(URL_CASOS, headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401
    assert "expiró" in r.json()["mensaje"]


def test_capturista_no_asignado_no_puede_ver_ni_capturar(cliente):
    assert (
        cliente.get(
            "/api/v1/capturista/casos/1/evidencias", headers=OTRO_CAPTURISTA
        ).status_code
        == 403
    )
    r = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(),
        headers=OTRO_CAPTURISTA,
    )
    assert r.status_code == 403


def test_investigador_asignado_lee_pero_no_captura(cliente, crear):
    crear()
    assert (
        cliente.get(
            "/api/v1/capturista/casos/1/evidencias", headers=INVESTIGADOR
        ).status_code
        == 200
    )
    r = cliente.post(
        "/api/v1/capturista/casos/1/evidencias",
        json=datos_evidencia(),
        headers=INVESTIGADOR,
    )
    assert r.status_code == 403


def test_caso_cerrado_no_admite_captura(cliente):
    r = cliente.post(
        "/api/v1/capturista/casos/4/evidencias",
        json=datos_evidencia(),
        headers=CAPTURISTA,
    )
    assert r.status_code == 409


def test_caso_inexistente_responde_404(cliente):
    r = cliente.get("/api/v1/capturista/casos/999/evidencias", headers=CAPTURISTA)
    assert r.status_code == 404
