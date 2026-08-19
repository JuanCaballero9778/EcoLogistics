from decimal import Decimal, ROUND_HALF_UP
from app.domain.entities.emission import CarbonEmissionsResult
from app.domain.services.emission_strategies import EmissionStrategyFactory
from app.domain.value_objects.cargo import TransportParameters
from app.domain.value_objects.vehicle_type import VehicleType


class CarbonTrackerCalculatorService:
    """Servicio de Dominio responsable de orquestar el cálculo de huella de carbono."""

    _CARGO_WEIGHT_MULTIPLIER = Decimal("0.05")
    _ROUNDING_PRECISION = Decimal("0.01")

    def calculate(
        self,
        vehicle_type: VehicleType,
        distance_km: Decimal,
        load_tons: Decimal,
        efficiency_factor: Decimal,
    ) -> CarbonEmissionsResult:
        """
        Ejecuta el cálculo de emisiones de CO2e en kg.

        :param vehicle_type: Tipo de vehículo (ELECTRIC, DIESEL, HYBRID).
        :param distance_km: Distancia recorrida en kilómetros.
        :param load_tons: Peso de la carga en toneladas.
        :param efficiency_factor: Factor de eficiencia de combustible/energía (> 0).
        :return: Instancia de CarbonEmissionsResult con el resultado redondeado a 2 decimales.
        """
        # 1. Validar parámetros de transporte mediante Value Object
        params = TransportParameters(
            distance_km=distance_km,
            load_tons=load_tons,
            efficiency_factor=efficiency_factor,
        )

        # 2. Obtener estrategia según el tipo de vehículo (OCP / Strategy Pattern)
        strategy = EmissionStrategyFactory.get_strategy(vehicle_type)
        base_factor = strategy.base_emission_factor

        # 3. Aplicar fórmula de cálculo de emisión:
        # CO2e = (distance_km * emission_factor * (1 + load_tons * 0.05)) / efficiency_factor
        load_adjustment = Decimal("1") + (params.load_tons * self._CARGO_WEIGHT_MULTIPLIER)
        raw_co2e = (params.distance_km * base_factor * load_adjustment) / params.efficiency_factor

        # 4. Redondear a 2 decimales de forma precisa
        total_co2e_kg = raw_co2e.quantize(self._ROUNDING_PRECISION, rounding=ROUND_HALF_UP)

        return CarbonEmissionsResult(
            vehicle_type=vehicle_type,
            distance_km=params.distance_km,
            load_tons=params.load_tons,
            efficiency_factor=params.efficiency_factor,
            emission_factor=base_factor,
            total_co2e_kg=total_co2e_kg,
        )