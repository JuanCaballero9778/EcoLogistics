from decimal import Decimal
import pytest
from fastapi import status
from fastapi.testclient import TestClient

from app.application.dtos.carbon_dtos import CalculateEmissionsCommand
from app.application.use_cases.calculate_emission import CalculateEmissionsUseCase
from app.domain.exceptions.domain_exceptions import (
    InvalidVehicleTypeError,
    NegativeValueError,
    ZeroEfficiencyError,
)
from app.domain.services.calculator import CarbonTrackerCalculatorService
from app.domain.value_objects.cargo import TransportParameters
from app.domain.value_objects.vehicle_type import VehicleType
from app.main import app

# Instancia del cliente HTTP para pruebas de integración
client = TestClient(app)


# ==============================================================================
# 1. PRUEBAS UNITARIAS DE DOMINIO Y CASO DE USO (HAPPY PATH)
# ==============================================================================

class TestCarbonTrackerDomainSuccess:
    """Pruebas unitarias para validar los cálculos matemáticos de emisión por vehículo."""

    @pytest.mark.parametrize(
        "vehicle_type, distance_km, load_tons, efficiency_factor, expected_factor, expected_co2e",
        [
            # DIESEL: (100 * 0.85 * (1 + 10 * 0.05)) / 1.0 = 100 * 0.85 * 1.5 = 127.50
            (VehicleType.DIESEL, Decimal("100.0"), Decimal("10.0"), Decimal("1.0"), Decimal("0.85"), Decimal("127.50")),
            # HYBRID: (200 * 0.55 * (1 + 5 * 0.05)) / 1.2 = (110 * 1.25) / 1.2 = 137.5 / 1.2 = 114.5833... -> 114.58
            (VehicleType.HYBRID, Decimal("200.0"), Decimal("5.0"), Decimal("1.2"), Decimal("0.55"), Decimal("114.58")),
            # ELECTRIC: (150 * 0.15 * (1 + 2 * 0.05)) / 0.9 = (22.5 * 1.1) / 0.9 = 24.75 / 0.9 = 27.50
            (VehicleType.ELECTRIC, Decimal("150.0"), Decimal("2.0"), Decimal("0.9"), Decimal("0.15"), Decimal("27.50")),
        ],
    )
    def test_calculate_emissions_success_cases(
        self,
        vehicle_type: VehicleType,
        distance_km: Decimal,
        load_tons: Decimal,
        efficiency_factor: Decimal,
        expected_factor: Decimal,
        expected_co2e: Decimal,
    ) -> None:
        service = CarbonTrackerCalculatorService()
        result = service.calculate(
            vehicle_type=vehicle_type,
            distance_km=distance_km,
            load_tons=load_tons,
            efficiency_factor=efficiency_factor,
        )

        assert result.vehicle_type == vehicle_type
        assert result.distance_km == distance_km
        assert result.load_tons == load_tons
        assert result.efficiency_factor == efficiency_factor
        assert result.emission_factor == expected_factor
        assert result.total_co2e_kg == expected_co2e

    def test_use_case_execution_success(self) -> None:
        """Verifica que el Caso de Uso orqueste correctamente el cálculo desde el Command."""
        use_case = CalculateEmissionsUseCase()
        command = CalculateEmissionsCommand(
            vehicle_type=VehicleType.DIESEL,
            distance_km=Decimal("100.0"),
            load_tons=Decimal("0.0"),
            efficiency_factor=Decimal("1.0"),
        )

        response = use_case.execute(command)

        # (100 * 0.85 * 1.0) / 1.0 = 85.00
        assert response.total_co2e_kg == Decimal("85.00")
        assert response.emission_factor == Decimal("0.85")


# ==============================================================================
# 2. PRUEBAS DE CASOS DE BORDE VÁLIDOS (EDGE CASES)
# ==============================================================================

class TestCarbonTrackerEdgeCases:
    """Pruebas para escenarios límite numéricamente válidos."""

    def test_distance_zero_returns_zero_co2(self) -> None:
        """Cualquier vehículo con 0 km recorridos debe generar 0.00 kg CO2e."""
        service = CarbonTrackerCalculatorService()
        result = service.calculate(
            vehicle_type=VehicleType.DIESEL,
            distance_km=Decimal("0.0"),
            load_tons=Decimal("25.0"),
            efficiency_factor=Decimal("1.0"),
        )
        assert result.total_co2e_kg == Decimal("0.00")

    def test_load_tons_zero_returns_unweighted_co2(self) -> None:
        """Carga en 0 toneladas no debe aplicar el multiplicador adicional por peso."""
        service = CarbonTrackerCalculatorService()
        # (100 * 0.85 * (1 + 0 * 0.05)) / 1.0 = 85.00
        result = service.calculate(
            vehicle_type=VehicleType.DIESEL,
            distance_km=Decimal("100.0"),
            load_tons=Decimal("0.0"),
            efficiency_factor=Decimal("1.0"),
        )
        assert result.total_co2e_kg == Decimal("85.00")


# ==============================================================================
# 3. PRUEBAS UNITARIAS DE EXCEPCIONES Y REGLAS DE NEGOCIO
# ==============================================================================

class TestCarbonTrackerDomainExceptions:
    """Verifica que la capa de dominio arroje las excepciones apropiadas ante datos fuera de norma."""

    def test_negative_distance_raises_negative_value_error(self) -> None:
        with pytest.raises(NegativeValueError) as exc_info:
            TransportParameters(
                distance_km=Decimal("-10.0"),
                load_tons=Decimal("5.0"),
                efficiency_factor=Decimal("1.0"),
            )
        assert "distance_km" in exc_info.value.message
        assert exc_info.value.details["value"] == Decimal("-10.0")

    def test_negative_load_tons_raises_negative_value_error(self) -> None:
        with pytest.raises(NegativeValueError) as exc_info:
            TransportParameters(
                distance_km=Decimal("100.0"),
                load_tons=Decimal("-1.5"),
                efficiency_factor=Decimal("1.0"),
            )
        assert "load_tons" in exc_info.value.message
        assert exc_info.value.details["value"] == Decimal("-1.5")

    @pytest.mark.parametrize("zero_or_negative_eff", [Decimal("0.0"), Decimal("-0.5")])
    def test_zero_or_negative_efficiency_raises_zero_efficiency_error(
        self, zero_or_negative_eff: Decimal
    ) -> None:
        with pytest.raises(ZeroEfficiencyError) as exc_info:
            TransportParameters(
                distance_km=Decimal("100.0"),
                load_tons=Decimal("10.0"),
                efficiency_factor=zero_or_negative_eff,
            )
        assert "factor de eficiencia debe ser estrictamente mayor a cero" in exc_info.value.message
        assert exc_info.value.details["efficiency_factor"] == zero_or_negative_eff

    def test_vehicle_type_from_str_invalid_raises_value_error(self) -> None:
        with pytest.raises(ValueError) as exc_info:
            VehicleType.from_str("KEROSENE")
        assert "Tipo de vehículo inválido" in str(exc_info.value)


# ==============================================================================
# 4. PRUEBAS DE INTEGRACIÓN HTTP (FASTAPI TESTCLIENT)
# ==============================================================================

class TestCarbonTrackerAPIIntegration:
    """Pruebas de integración sobre el endpoint POST /api/v1/carbon/calculate."""

    ENDPOINT = "/api/v1/carbon/calculate"

    def test_api_calculate_success_diesel(self) -> None:
        """Verifica una solicitud exitosa HTTP 200 con respuesta JSON válida."""
        payload = {
            "vehicle_type": "DIESEL",
            "distance_km": 150.5,
            "load_tons": 12.0,
            "efficiency_factor": 1.1,
        }

        response = client.post(self.ENDPOINT, json=payload)

        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["vehicle_type"] == "DIESEL"
        assert Decimal(str(data["distance_km"])) == Decimal("150.5")
        assert Decimal(str(data["load_tons"])) == Decimal("12.0")
        assert Decimal(str(data["efficiency_factor"])) == Decimal("1.1")
        assert Decimal(str(data["emission_factor"])) == Decimal("0.85")
        assert Decimal(str(data["total_co2e_kg"])) == Decimal("186.07")

    def test_api_calculate_domain_exception_zero_efficiency(self) -> None:
        """Verifica que un error de dominio de eficiencia 0 devuelva HTTP 400 Bad Request."""
        payload = {
            "vehicle_type": "ELECTRIC",
            "distance_km": 100.0,
            "load_tons": 5.0,
            "efficiency_factor": 0,
        }

        response = client.post(self.ENDPOINT, json=payload)

        # NOTA: Pydantic v2 interceptará gt=0 y devolverá HTTP 422 Unprocessable Entity
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        errors = response.json()["detail"]
        assert any("efficiency_factor" in err["loc"] for err in errors)

    def test_api_calculate_domain_exception_negative_values_pydantic(self) -> None:
        """Verifica la intercepción de Pydantic v2 para valores negativos."""
        payload = {
            "vehicle_type": "HYBRID",
            "distance_km": -50.0,
            "load_tons": 10.0,
            "efficiency_factor": 1.0,
        }

        response = client.post(self.ENDPOINT, json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        errors = response.json()["detail"]
        assert errors[0]["loc"] == ["body", "distance_km"]

    def test_api_calculate_invalid_vehicle_type(self) -> None:
        """Verifica rechazo con HTTP 422 si se envía un tipo de vehículo no soportado."""
        payload = {
            "vehicle_type": "GASOLINE",
            "distance_km": 100.0,
            "load_tons": 5.0,
            "efficiency_factor": 1.0,
        }

        response = client.post(self.ENDPOINT, json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert "detail" in data

    def test_api_calculate_missing_required_fields(self) -> None:
        """Verifica HTTP 422 ante payload incompleto o con campos faltantes."""
        payload = {
            "vehicle_type": "DIESEL",
            "distance_km": 100.0,
            # 'load_tons' y 'efficiency_factor' omitidos
        }

        response = client.post(self.ENDPOINT, json=payload)

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        data = response.json()
        assert len(data["detail"]) >= 2  # Faltan 2 campos requeridos