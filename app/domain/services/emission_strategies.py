from abc import ABC, abstractmethod
from decimal import Decimal
from app.domain.exceptions.domain_exceptions import InvalidVehicleTypeError
from app.domain.value_objects.vehicle_type import VehicleType


class EmissionStrategy(ABC):
    """Interfaz abstracta (Strategy) para el cálculo del factor de emisión por vehículo."""

    @property
    @abstractmethod
    def base_emission_factor(self) -> Decimal:
        """Factor base de emisión en kg CO2/km."""
        pass


class DieselEmissionStrategy(EmissionStrategy):
    """Estrategia para vehículos DIESEL."""

    @property
    def base_emission_factor(self) -> Decimal:
        return Decimal("0.85")


class HybridEmissionStrategy(EmissionStrategy):
    """Estrategia para vehículos HÍBRIDOS."""

    @property
    def base_emission_factor(self) -> Decimal:
        return Decimal("0.55")


class ElectricEmissionStrategy(EmissionStrategy):
    """Estrategia para vehículos ELÉCTRICOS."""

    @property
    def base_emission_factor(self) -> Decimal:
        return Decimal("0.15")


class EmissionStrategyFactory:
    """Fábrica para resolver la estrategia correspondiente según el tipo de vehículo."""

    _strategies: dict[VehicleType, EmissionStrategy] = {
        VehicleType.DIESEL: DieselEmissionStrategy(),
        VehicleType.HYBRID: HybridEmissionStrategy(),
        VehicleType.ELECTRIC: ElectricEmissionStrategy(),
    }

    @classmethod
    def get_strategy(cls, vehicle_type: VehicleType | str) -> EmissionStrategy:
        """
        Devuelve la estrategia correspondiente.
        Acepta tanto el Enum VehicleType como una cadena de forma segura y defensiva.
        """
        target_type = vehicle_type

        # Intento de parseo seguro si la entrada viene como string
        if isinstance(vehicle_type, str) and not isinstance(vehicle_type, VehicleType):
            try:
                target_type = VehicleType.from_str(vehicle_type)
            except (ValueError, KeyError):
                raise InvalidVehicleTypeError(str(vehicle_type))

        strategy = cls._strategies.get(target_type)  # type: ignore
        if not strategy:
            # Extracción defensiva del valor para evitar AttributeError
            raw_value = target_type.value if isinstance(target_type, VehicleType) else str(target_type)
            raise InvalidVehicleTypeError(raw_value)

        return strategy