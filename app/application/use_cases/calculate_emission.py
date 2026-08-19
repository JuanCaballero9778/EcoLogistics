from app.application.dtos.carbon_dtos import (
    CalculateEmissionsCommand,
    EmissionsResponseDTO,
)
from app.domain.services.calculator import CarbonTrackerCalculatorService


class CalculateEmissionsUseCase:
    """Caso de uso para orquestar el cálculo de huella de carbono."""

    def __init__(self, calculator_service: CarbonTrackerCalculatorService) -> None:
        """Inyección explícita de dependencias (Evita reinicializaciones ocultas)."""
        self._calculator_service = calculator_service

    def execute(self, command: CalculateEmissionsCommand) -> EmissionsResponseDTO:
        """Ejecuta la orquestación del cálculo de emisiones."""
        result = self._calculator_service.calculate(
            vehicle_type=command.vehicle_type,
            distance_km=command.distance_km,
            load_tons=command.load_tons,
            efficiency_factor=command.efficiency_factor,
        )

        return EmissionsResponseDTO(
            vehicle_type=result.vehicle_type,
            distance_km=result.distance_km,
            load_tons=result.load_tons,
            efficiency_factor=result.efficiency_factor,
            emission_factor=result.emission_factor,
            total_co2e_kg=result.total_co2e_kg,
        )