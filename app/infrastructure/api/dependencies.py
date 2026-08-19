from app.application.use_cases.calculate_emission import CalculateEmissionsUseCase
from app.domain.services.calculator import CarbonTrackerCalculatorService


def get_calculator_service() -> CarbonTrackerCalculatorService:
    return CarbonTrackerCalculatorService()


def get_calculate_emissions_use_case() -> CalculateEmissionsUseCase:
    calculator_service = get_calculator_service()
    return CalculateEmissionsUseCase(calculator_service=calculator_service)