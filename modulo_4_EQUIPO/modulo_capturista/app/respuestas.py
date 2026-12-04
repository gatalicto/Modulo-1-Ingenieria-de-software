"""Formato estándar de respuesta de la plataforma UDINT (GUIA_DE_ESTILOS §3)."""

from typing import Any

from fastapi import FastAPI, HTTPException, Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse


def ok(data: Any = None, mensaje: str = "Operación realizada correctamente") -> dict:
    return {"ok": True, "data": jsonable_encoder(data), "mensaje": mensaje}


def _error(status: int, mensaje: str, data: Any = None) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={"ok": False, "data": jsonable_encoder(data), "mensaje": mensaje},
    )


def registrar_manejadores(app: FastAPI) -> None:
    @app.exception_handler(HTTPException)
    async def _http(_: Request, exc: HTTPException):
        respuesta = _error(exc.status_code, str(exc.detail))
        if exc.headers:
            respuesta.headers.update(exc.headers)
        return respuesta

    @app.exception_handler(RequestValidationError)
    async def _validacion(_: Request, exc: RequestValidationError):
        errores = [
            {
                "campo": ".".join(str(p) for p in e.get("loc", [])[1:]),
                "mensaje": e.get("msg", ""),
            }
            for e in exc.errors()
        ]
        return _error(422, "Los datos enviados no son válidos", errores)
