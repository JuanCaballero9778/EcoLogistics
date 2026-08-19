from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.domain.value_objects.vehicle_type import VehicleType


class CalculateEmissionsRequestSchema(BaseModel):
    """Schema Pydantic v2 robustecido contra ataques DoS por magnitudes numéricas."""

    model_config = ConfigDict(
        use_enum_values=False,
        json_schema_extra={
            "example": {
                "vehicle_type": "DIESEL",
                "distance_km": 150.5,
                "load_tons": 12.0,
                "efficiency_factor": 1.1,
            }
        },
    )

    vehicle_type: VehicleType = Field(
        ...,
        description="Tipo de vehículo (DIESEL, HYBRID, ELECTRIC)",
    )
    # Mitigación DoS: Limitamos dígitos totales, decimales y valor máximo realista (ej. 1M km)
    distance_km: Decimal = Field(
        ...,
        ge=0,
        le=Decimal("1000000.00"),
        max_digits=10,
        decimal_places=2,
        description="Distancia recorrida en km (0 a 1,000,000)",
        examples=[150.5],
    )
    load_tons: Decimal = Field(
        ...,
        ge=0,
        le=Decimal("10000.00"),
        max_digits=8,
        decimal_places=2,
        description="Peso de la carga en toneladas (0 a 10,000)",
        examples=[12.0],
    )
    efficiency_factor: Decimal = Field(
        ...,
        gt=0,
        le=Decimal("100.00"),
        max_digits=5,
        decimal_places=2,
        description="Factor de eficiencia (> 0 y <= 100)",
        examples=[1.1],
    )


class CalculateEmissionsResponseSchema(BaseModel):
    """Schema Pydantic v2 para estructurar la respuesta del API."""

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "vehicle_type": "DIESEL",
                "distance_km": 150.5,
                "load_tons": 12.0,
                "efficiency_factor": 1.1,
                "emission_factor": 0.85,
                "total_co2e_kg": 204.68,
            }
        }
    )

    vehicle_type: VehicleType
    distance_km: Decimal
    load_tons: Decimal
    efficiency_factor: Decimal
    emission_factor: Decimal
    total_co2e_kg: Decimal