from dataclasses import dataclass
from decimal import Decimal
from app.domain.value_objects.vehicle_type import VehicleType


@dataclass(frozen=True)
class CarbonEmissionsResult:
    """Entidad inmutable que representa el cálculo final de emisiones de CO2e."""

    vehicle_type: VehicleType
    distance_km: Decimal
    load_tons: Decimal
    efficiency_factor: Decimal
    emission_factor: Decimal
    total_co2e_kg: Decimal