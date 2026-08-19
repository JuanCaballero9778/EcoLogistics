# Carbon Tracker Service (EcoLogistics)

Microservicio en **Python/FastAPI** diseñado para calcular auditorías de emisiones de $CO_2e$ ($	ext{kg CO}_2	ext{e}$) en transporte logístico, implementando **Arquitectura Limpia (Hexagonal)** y cumpliendo con los principios SOLID.

---

## 1. Stack Tecnológico

* **Lenguaje:** Python 3.11+
* **Framework Web:** FastAPI
* **Validación de Datos:** Pydantic v2
* **Servidor ASGI:** Uvicorn
* **Pruebas Unitarias e Integración:** PyTest, HTTPX

---

## 2. Arquitectura

El proyecto adopta **Arquitectura Limpia / Hexagonal**, dividida en tres capas principales desacopladas:

1. **Capa de Dominio (`app/domain`):** Lógica pura de negocio, Value Objects, Entidades y Servicios de Dominio. Cero dependencias de frameworks externos.
2. **Capa de Aplicación (`app/application`):** Casos de Uso y DTOs que orquestan los flujos del sistema.
3. **Capa de Infraestructura (`app/infrastructure`):** Adaptadores de entrada/salida, endpoints HTTP de FastAPI, esquemas de validación de Pydantic v2 y configuración global.

```text
carbon_tracker_service/
├── app/
│   ├── domain/             # Lógica pura de negocio (Entidades, Value Objects, Excepciones, Servicios)
│   ├── application/        # Casos de uso y DTOs
│   ├── infrastructure/     # Adaptadores HTTP (FastAPI), Schemas (Pydantic v2), Inyección de dependencias
│   └── main.py             # Punto de entrada de FastAPI
├── tests/                  # Suite de pruebas con PyTest
└── requirements.txt
```

---

## 3. Cómo Ejecutar el Proyecto y las Pruebas

### 3.1. Creación y Activación del Entorno Virtual

* **Linux / macOS:**
```bash
python3 -m venv venv
source venv/bin/activate
```

* **Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3.2. Instalación de Dependencias

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

### 3.3. Ejecución del Servidor de Desarrollo

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

* **Servidor en local:** `http://localhost:8000`
* **Documentación Swagger UI:** `http://localhost:8000/docs`
* **Documentación ReDoc:** `http://localhost:8000/redoc`

### 3.4. Ejecución de la Suite de Pruebas

```bash
pytest --cov=app --cov-report=term-missing --cov-report=html
```

---

## 4. Cálculo de $CO_2$

El cálculo de la huella de carbono utiliza el **Patrón Strategy** para determinar el factor base por tipo de vehículo y aplica la siguiente fórmula con precisión `Decimal` (redondeada a 2 decimales):

$$
\text{CO}_2\text{e} =
\frac{
\text{distance\_km} \times
\text{emission\_factor} \times
(1 + \text{load\_tons} \times 0.05)
}{
\text{efficiency\_factor}
}
$$

### Factores Base por Vehículo

* **DIESEL:** $0.85\text{ kg CO}_2/\text{km}$
* **HYBRID:** $0.55\text{ kg CO}_2/\text{km}$
* **ELECTRIC:** $0.15\text{ kg CO}_2/\text{km}$

---

## 5. Estructura de Carpetas

```text
carbon_tracker_service/
├── app/
│   ├── __init__.py
│   ├── domain/
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   └── emission.py
│   │   ├── value_objects/
│   │   │   ├── vehicle_type.py
│   │   │   └── cargo.py
│   │   ├── exceptions/
│   │   │   └── domain_exceptions.py
│   │   └── services/
│   │       ├── emission_strategies.py
│   │       └── calculator.py
│   ├── application/
│   │   ├── __init__.py
│   │   ├── use_cases/
│   │   │   └── calculate_emissions.py
│   │   └── dtos/
│   │       └── carbon_dtos.py
│   ├── infrastructure/
│   │   ├── __init__.py
│   │   ├── api/
│   │   │   ├── v1/
│   │   │   │   └── schemas/
│   │   │   │       └── carbon_schema.py
│   │   │   ├── dependencies.py
│   │   │   ├── exception_handlers.py
│   │   │   └── routes.py
│   └── main.py
├── tests/
│   └── test_carbon_tracker.py
├── requirements.txt
└── README.md
```

---

## 6. Funciones y Rutas de la API

### Endpoint: `POST /api/v1/carbon/calculate`

* **Descripción:** Calcula la huella de carbono de un trayecto logístico.
* **Cuerpo de la Petición (Request Body):**
```json
{
  "vehicle_type": "DIESEL",
  "distance_km": 150.5,
  "load_tons": 12.0,
  "efficiency_factor": 1.1
}
```

* **Respuesta Exitosa (200 OK):**
```json
{
  "vehicle_type": "DIESEL",
  "distance_km": 150.5,
  "load_tons": 12.0,
  "efficiency_factor": 1.1,
  "emission_factor": 0.85,
  "total_co2e_kg": 186.07
}
```

---


### Paso 7 — Salida del Prompt 3 (Lógica de Dominio y Patrón Strategy Inicial) - Refinamiento

El **Prompt 3** generó la siguiente implementación para el patrón Strategy en la capa de dominio:

```python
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
    def get_strategy(cls, vehicle_type: VehicleType) -> EmissionStrategy:
        strategy = cls._strategies.get(vehicle_type)
        if not strategy:
            raise InvalidVehicleTypeError(vehicle_type.value)
        return strategy

```

### Paso 7.1 — Refactorización y Refinamiento del Desarrollador (Iterative Refinement)

#### Análisis de la Falencia
Al revisar el código propuesto por la IA en el Prompt 3, identifiqué dos problemas en tiempo de ejecución:

1. **Susceptibilidad a `AttributeError`:** Si en runtime se pasa una cadena o un tipo no esperado en `vehicle_type`, la expresión `vehicle_type.value` rompe con `AttributeError` antes de lanzar la excepción de dominio `InvalidVehicleTypeError`.
2. **Rigidez de tipos:** El manejo de excepciones debe soportar la conversión segura si recibe un `str` directamente desde capas externas sin romperse antes de la validación.

#### Código Refactorizado (Versión Final)

```python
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
```

## 8. Manejo de Pruebas

### 8.1. Automated Testing (PyTest)

Se realiza cobertura unitaria e integral en `tests/test_carbon_tracker.py` evaluando:

1. **Casos Exitosos (Happy Path):** Cálculos exactos para cada tipo de vehículo.
2. **Casos Límite (Edge Cases):** Distancia o carga en $0$.
3. **Excepciones de Dominio:** Captura de valores negativos o eficiencia menor/igual a $0$.
4. **Pruebas de Integración HTTP:** Validación de códigos de respuesta `200`, `400` y `422` usando `TestClient`.

### 8.2. Pruebas HTTP Manuales (`curl`)

```bash
curl -X POST "http://localhost:8000/api/v1/carbon/calculate"      -H "Content-Type: application/json"      -d '{
       "vehicle_type": "DIESEL",
       "distance_km": 150.5,
       "load_tons": 12.0,
       "efficiency_factor": 1.1
     }'
```

---

## 9. Bitácora de Prompts y Técnicas Utilizadas

La solución se construyó progresivamente dividida en **7 prompts**:

| # | Nombre del Prompt | Técnica Utilizada |
| --- | --- | --- |
| **1** | Definición de Rol, Arquitectura y Cadena de Pensamiento | Persona / Role Prompting + Chain-of-Thought (CoT) |
| **2** | Entorno de Ejecución, Despliegue y Guía de Uso | Zero-shot Prompting, con Role Prompting |
| **3** | Lógica Matemática de Dominio (Estrategia OCP) | Zero-shot Prompting (Instrucción Directa) |
| **4** | Esquemas con Pydantic v2 y Casos de Uso | Few-shot Prompting |
| **5** | Controlador FastAPI, Manejo de Errores y Entrypoint | Zero-shot Prompting (Instrucción Directa)  |
| **6** | Suite de Pruebas Unitarias y Casos de Borde con PyTest | Zero-shot Prompting (Instrucción Directa) |
| **7** | Revisión de Código (Code Review: Seguridad y Rendimiento) | Zero-shot Prompting (Instrucción Directa) |

---

## 10. Code Review y Aceptación de Cambios

Durante la etapa de auditoría (Prompt 7), se identificaron hallazgos clave que fueron corregidos y aceptados:

1. **Vulnerabilidad DoS por Números Desbordantes:**
   * *Hallazgo:* Pydantic permitía magnitudes arbitrariamente grandes de `Decimal`, pudiendo agotar el CPU.
   * *Cambio Aceptado:* Se agregaron límites estrictos (`max_digits`, `decimal_places`, `le`) en `CalculateEmissionsRequestSchema`.

2. **Bloqueo del Event Loop por Funciones Sincrónicas:**
   * *Hallazgo:* El uso de `async def` en endpoints con cómputo sincrónico bloqueaba el Event Loop principal.
   * *Cambio Aceptado:* Se cambió la firma del endpoint a `def` sincrónico para que FastAPI lo procese mediante el `ThreadPoolExecutor` interno.

3. **Mejora en Inyección de Dependencias:**
   * *Hallazgo:* Instanciación implícita de servicios dentro del constructor del Caso de Uso.
   * *Cambio Aceptado:* Se exigió la inyección explícita para evitar reinstanciaciones innecesarias en memoria.

---

## 11. REFLEXION CRITICA SOBRE EL USO DE LA IA

> La IA es una herramienta que impulsa el valor del ingeniero tanto en el tiempo dedicado, la implementación y las ideas. No significa que podamos abusar de ella y copiar y pegar el código que entregó, sino que es una serie de pasos para evaluar, pensar y refactorizar por nosotros mismos los códigos que nos ha entregado o replantear los prompts para que mejore las respuestas, a la vez que se aprende y conoce qué hace el código para proponer nuevas mejoras en cuanto a la seguridad. Durante el proceso se evidenció riesgos críticos de seguridad y rendimiento: el LLM generó inicialmente un endpoint `async def` para operaciones sincrónicas que habrían congelado el Event Loop en producción, además de omitir límites superiores en los tipos `Decimal` de Pydantic, exponiendo la API a ataques DoS. Esto demuestra que la Inteligencia Artificial Generativa no reemplaza el criterio ni la auditoría técnica de un desarrollador senior, sino que requiere una supervisión humana rigurosa mediante ingeniería de prompts avanzada y procesos continuos de Code Review para garantizar software seguro, eficiente y listo para producción.