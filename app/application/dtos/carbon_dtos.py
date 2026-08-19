from dataclasses import dataclass
from decimal import Decimal
from app.domain.value_objects.vehicle_type import VehicleType


@dataclass(frozen=True)
class CalculateEmissionsCommand:
    """DTO / Comando de entrada para ejecutar el caso de uso."""

    vehicle_type: VehicleType
    distance_km: Decimal
    load_tons: Decimal
    efficiency_factor: Decimal


@dataclass(frozen=True)
class EmissionsResponseDTO:
    """DTO de salida retornado por el caso de uso."""

    vehicle_type: VehicleType
    distance_km: Decimal
    load_tons: Decimal
    efficiency_factor: Decimal
    emission_factor: Decimal
    total_co2e_kg: Decimal