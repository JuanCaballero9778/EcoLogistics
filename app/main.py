from fastapi import FastAPI
from app.domain.exceptions.domain_exceptions import DomainException
from app.infrastructure.api.exception_handlers import (
    domain_exception_handler,
    global_exception_handler,
)
from app.infrastructure.api.routes import router as carbon_router


def create_app() -> FastAPI:
    """Fabrica de la aplicación FastAPI."""
    app = FastAPI(
        title="EcoLogistics - Carbon Tracker Service",
        description="Microservicio desacoplado para el cálculo y auditoría de emisiones de CO2e en transporte.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Registrar Routers
    app.include_router(carbon_router)

    # Registrar Manejadores de Excepciones
    app.add_exception_handler(DomainException, domain_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)