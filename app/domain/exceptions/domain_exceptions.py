from typing import Any


class DomainException(Exception):
    """Excepción base para todos los errores de la capa de dominio."""

    def __init__(self, message: str, details: Any = None) -> None:
        super().__init__(message)
        self.message = message
        self.details = details


class NegativeValueError(DomainException):
    """Se lanza cuando un valor numérico ingresado es negativo."""

    def __init__(self, field_name: str, value: Any) -> None:
        message = f"El campo '{field_name}' no puede ser negativo. Valor recibido: {value}"
        super().__init__(message, details={"field": field_name, "value": value})


class InvalidVehicleTypeError(DomainException):
    """Se lanza cuando el tipo de vehículo proporcionado no está soportado."""

    def __init__(self, vehicle_type: str) -> None:
        message = f"Tipo de vehículo no soportado o inválido: '{vehicle_type}'."
        super().__init__(message, details={"vehicle_type": vehicle_type})


class ZeroEfficiencyError(DomainException):
    """Se lanza cuando el factor de eficiencia es igual o menor a cero."""

    def __init__(self, value: Any) -> None:
        message = (
            f"El factor de eficiencia debe ser estrictamente mayor a cero (evita división por cero). "
            f"Valor recibido: {value}"
        )
        super().__init__(message, details={"efficiency_factor": value})