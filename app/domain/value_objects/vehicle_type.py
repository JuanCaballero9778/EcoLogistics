from enum import Enum


class VehicleType(str, Enum):
    """Enum que representa los tipos de vehículos soportados."""

    DIESEL = "DIESEL"
    HYBRID = "HYBRID"
    ELECTRIC = "ELECTRIC"

    @classmethod
    def from_str(cls, value: str) -> "VehicleType":
        """Convierte una cadena a VehicleType de forma insensible a mayúsculas/minúsculas."""
        try:
            return cls[value.strip().upper()]
        except KeyError:
            raise ValueError(f"Tipo de vehículo inválido: {value}")