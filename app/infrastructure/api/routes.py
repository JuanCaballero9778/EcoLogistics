from fastapi import APIRouter, Depends, status
from app.application.dtos.carbon_dtos import CalculateEmissionsCommand
from app.application.use_cases.calculate_emission import CalculateEmissionsUseCase
from app.infrastructure.api.dependencies import get_calculate_emissions_use_case
from app.infrastructure.api.v1.schemas.carbon_schema import (
    CalculateEmissionsRequestSchema,
    CalculateEmissionsResponseSchema,
)

router = APIRouter(prefix="/api/v1/carbon", tags=["Carbon Footprint"])


@router.post(
    "/calculate",
    response_model=CalculateEmissionsResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="Calcular emisiones de CO2e para transporte logístico",
    description=(
        "Calcula el total de kg CO2e emitidos según el tipo de vehículo, "
        "distancia recorrida en km, carga transportada en toneladas y factor de eficiencia."
    ),
)
def calculate_carbon_emissions(
    payload: CalculateEmissionsRequestSchema,
    use_case: CalculateEmissionsUseCase = Depends(get_calculate_emissions_use_case),
) -> CalculateEmissionsResponseSchema:
    """
    Endpoint sincrónico (`def` en lugar de `async def`).
    FastAPI lo ejecuta automáticamente en un threadpool, evitando bloquear el Event Loop.
    """
    command = CalculateEmissionsCommand(
        vehicle_type=payload.vehicle_type,
        distance_km=payload.distance_km,
        load_tons=payload.load_tons,
        efficiency_factor=payload.efficiency_factor,
    )

    result_dto = use_case.execute(command)

    return CalculateEmissionsResponseSchema(
        vehicle_type=result_dto.vehicle_type,
        distance_km=result_dto.distance_km,
        load_tons=result_dto.load_tons,
        efficiency_factor=result_dto.efficiency_factor,
        emission_factor=result_dto.emission_factor,
        total_co2e_kg=result_dto.total_co2e_kg,
    )