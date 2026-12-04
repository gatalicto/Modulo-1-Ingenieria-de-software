"""Sesión, rol y permisos del Módulo Capturista.

RNF de seguridad: toda operación requiere sesión válida y el rol se valida en
el backend. Mientras el Equipo 2 publica su emisor de tokens se admiten dos
modos (AUTH_MODO):

* ``jwt``: encabezado ``Authorization: Bearer <token>`` firmado con HS256 y
  JWT_SECRETO. Reclamos esperados: ``id_usuario`` (o ``sub``) y ``rol``.
* ``desarrollo``: además del JWT, acepta ``X-Id-Usuario`` y ``X-Rol``.
  Solo para pruebas locales; en el ambiente integrado debe ir en ``jwt``.
"""

import base64
import hashlib
import hmac
import ipaddress
import json
import time
from dataclasses import dataclass

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.config import config
from app.database import get_db
from app.models import AsignacionCaso, Caso

ROLES_VALIDOS = {"CAPTURISTA", "INVESTIGADOR", "ADMINISTRADOR", "CONSULTOR", "SERVICIO"}
# Roles que pueden leer evidencia de cualquier caso (otros módulos y supervisión)
ROLES_LECTURA_GLOBAL = {"ADMINISTRADOR", "CONSULTOR", "SERVICIO"}
# Roles que deben estar asignados al caso para leer su evidencia
ROLES_LECTURA_ASIGNADA = {"CAPTURISTA", "INVESTIGADOR"}


@dataclass
class UsuarioActual:
    id_usuario: int
    rol: str
    ip: str | None = None


def _b64(texto: str) -> bytes:
    return base64.urlsafe_b64decode(texto + "=" * (-len(texto) % 4))


def decodificar_jwt(token: str, secreto: str) -> dict:
    """Valida un JWT HS256 y devuelve sus reclamos."""
    try:
        encabezado_b64, cuerpo_b64, firma_b64 = token.split(".")
        encabezado = json.loads(_b64(encabezado_b64))
        if encabezado.get("alg") != "HS256":
            raise ValueError("algoritmo no permitido")
        esperado = hmac.new(
            secreto.encode(), f"{encabezado_b64}.{cuerpo_b64}".encode(), hashlib.sha256
        ).digest()
        if not hmac.compare_digest(esperado, _b64(firma_b64)):
            raise ValueError("firma inválida")
        reclamos = json.loads(_b64(cuerpo_b64))
    except (ValueError, json.JSONDecodeError) as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido") from exc
    if "exp" in reclamos and float(reclamos["exp"]) < time.time():
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "La sesión expiró")
    return reclamos


def crear_jwt(reclamos: dict, secreto: str) -> str:
    """Utilidad para pruebas y demostración (el emisor real es el Equipo 2)."""

    def b64(datos: bytes) -> str:
        return base64.urlsafe_b64encode(datos).rstrip(b"=").decode()

    encabezado = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    cuerpo = b64(json.dumps(reclamos).encode())
    firma = hmac.new(
        secreto.encode(), f"{encabezado}.{cuerpo}".encode(), hashlib.sha256
    ).digest()
    return f"{encabezado}.{cuerpo}.{b64(firma)}"


def _ip_valida(valor: str | None) -> str | None:
    try:
        return str(ipaddress.ip_address(valor)) if valor else None
    except ValueError:
        return None


def obtener_usuario_actual(
    request: Request,
    authorization: str | None = Header(default=None),
    x_id_usuario: str | None = Header(default=None),
    x_rol: str | None = Header(default=None),
) -> UsuarioActual:
    ip = _ip_valida(request.client.host if request.client else None)
    id_usuario, rol = None, None

    if authorization and authorization.lower().startswith("bearer "):
        if not config.jwt_secreto:
            raise HTTPException(
                status.HTTP_401_UNAUTHORIZED, "JWT no configurado en el servidor"
            )
        reclamos = decodificar_jwt(authorization[7:].strip(), config.jwt_secreto)
        id_usuario = reclamos.get("id_usuario", reclamos.get("sub"))
        rol = reclamos.get("rol")
    elif config.auth_modo == "desarrollo" and x_id_usuario:
        id_usuario, rol = x_id_usuario, x_rol

    if id_usuario is None or rol is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            "Se requiere una sesión válida",
            headers={"WWW-Authenticate": "Bearer"},
        )
    try:
        id_usuario = int(id_usuario)
    except (TypeError, ValueError) as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Sesión inválida") from exc
    rol = str(rol).upper()
    if rol not in ROLES_VALIDOS:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Rol no reconocido")
    return UsuarioActual(id_usuario=id_usuario, rol=rol, ip=ip)


def obtener_caso(db: Session, id_caso: int) -> Caso:
    caso = db.get(Caso, id_caso)
    if not caso:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Caso no encontrado")
    return caso


def esta_asignado(db: Session, id_caso: int, id_usuario: int) -> bool:
    return (
        db.query(AsignacionCaso)
        .filter(
            AsignacionCaso.id_caso == id_caso,
            AsignacionCaso.id_usuario == id_usuario,
            AsignacionCaso.activo.is_(True),
        )
        .first()
        is not None
    )


def verificar_lectura(db: Session, usuario: UsuarioActual, id_caso: int) -> Caso:
    caso = obtener_caso(db, id_caso)
    if usuario.rol in ROLES_LECTURA_GLOBAL:
        return caso
    if usuario.rol in ROLES_LECTURA_ASIGNADA and esta_asignado(
        db, id_caso, usuario.id_usuario
    ):
        return caso
    raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene asignado este caso")


def verificar_escritura(db: Session, usuario: UsuarioActual, id_caso: int) -> Caso:
    """Solo un capturista asignado al caso puede agregar o cambiar evidencia."""
    caso = obtener_caso(db, id_caso)
    if usuario.rol != "CAPTURISTA":
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "Solo el rol Capturista puede modificar evidencia",
        )
    if not esta_asignado(db, id_caso, usuario.id_usuario):
        raise HTTPException(status.HTTP_403_FORBIDDEN, "No tiene asignado este caso")
    if caso.estatus == "CERRADO":
        raise HTTPException(
            status.HTTP_409_CONFLICT, "El caso está cerrado; no admite cambios"
        )
    return caso


def requerir_roles(*roles: str):
    def _dependencia(
        usuario: UsuarioActual = Depends(obtener_usuario_actual),
    ) -> UsuarioActual:
        if usuario.rol not in roles:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Rol sin permiso")
        return usuario

    return _dependencia


__all__ = [
    "UsuarioActual",
    "obtener_usuario_actual",
    "verificar_lectura",
    "verificar_escritura",
    "requerir_roles",
    "crear_jwt",
    "get_db",
]
