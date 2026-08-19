from dataclasses import dataclass
from decimal import Decimal
from app.domain.exceptions.domain_exceptions import NegativeValueError, ZeroEfficiencyError


@dataclass(frozen=True)
class TransportParameters:
    """Value Object que encapsula los parámetros de transporte y valida sus restricciones físicas."""

    distance_km: Decimal
    load_tons: Decimal
    efficiency_factor: Decimal

    def __post_init__(self) -> None:
        if self.distance_km < Decimal("0"):
            raise NegativeValueError("distance_km", self.distance_km)

        if self.load_tons < Decimal("0"):
            raise NegativeValueError("load_tons", self.load_tons)

        if self.efficiency_factor <= Decimal("0"):
            raise ZeroEfficiencyError(self.efficiency_factor)