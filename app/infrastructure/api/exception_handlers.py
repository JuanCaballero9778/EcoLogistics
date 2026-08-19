from fastapi import Request, status
from fastapi.responses import JSONResponse
from app.domain.exceptions.domain_exceptions import DomainException


async def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    """Captura excepciones de la capa de Dominio y las mapea a HTTP 400 Bad Request."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error_code": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
            "path": request.url.path,
        },
    )


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Captura cualquier error no controlado y devuelve una respuesta HTTP 500 generica."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "Ha ocurrido un error interno no esperado en el servidor.",
            "path": request.url.path,
        },
    )