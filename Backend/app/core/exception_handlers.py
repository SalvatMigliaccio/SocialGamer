import logging

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError

from app.core.exceptions import DuplicateReviewError, NotOwnerError

logger = logging.getLogger("app")


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(IntegrityError)
    async def integrity_error_handler(request: Request, exc: IntegrityError):
        return JSONResponse(
            status_code=409,
            content={"detail": "Conflitto con i dati esistenti"},
        )

    @app.exception_handler(DuplicateReviewError)
    async def duplicate_review_handler(request: Request, exc: DuplicateReviewError):
        return JSONResponse(
            status_code=409,
            content={"detail": "Hai già recensito questo gioco"},
        )

    @app.exception_handler(NotOwnerError)
    async def not_owner_handler(request: Request, exc: NotOwnerError):
        return JSONResponse(
            status_code=403,
            content={"detail": "Non sei autorizzato a modificare questa risorsa"},
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled exception on %s %s", request.method, request.url)
        return JSONResponse(
            status_code=500,
            content={"detail": "Errore interno del server"},
        )
