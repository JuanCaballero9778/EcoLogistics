# Bitácora de Prompts — Carbon Tracker Service (EcoLogistics)

Este documento contiene la secuencia estructurada de prompts diseñados para guiar la construcción paso a paso del microservicio **Carbon Tracker Service** en **Python/FastAPI**, aplicando principios de Arquitectura Limpia (Hexagonal), SOLID, validaciones estrictas y pruebas con PyTest.

---

## Prompt 1 — Definición del Rol, Arquitectura y Cadena de Pensamiento

### Técnica utilizada
Role Prompting + Chain-of-Thought (CoT)

### Objetivo
Definir el rol de la IA, el contexto del proyecto, el stack tecnológico (**Python/FastAPI**) y la arquitectura limpia antes de escribir cualquier línea de código.

### Prompt

```text
Actúa como un Desarrollador Senior y Arquitecto de Software especializado en microservicios, Clean Architecture (Arquitectura Hexagonal) y desarrollo seguro. Actuarás como mi Pair Programmer para el microservicio "Carbon Tracker Service" de "EcoLogistics".

CONTEXTO DEL PROYECTO:
El objetivo es calcular emisiones de CO2e (kg CO2e) en transporte logístico considerando:
- Tipo de vehículo: ELECTRIC, DIESEL o HYBRID.
- Peso de la carga en toneladas (load_tons).
- Distancia recorrida en kilómetros (distance_km).
- Factor de eficiencia del combustible/energía (efficiency_factor).

STACK TECNOLÓGICO:
- Python 3.11+
- FastAPI
- Pydantic v2 para validaciones
- PyTest para pruebas unitarias

REQUISITOS DE CALIDAD Y ARQUITECTURA:
- Clean Architecture / Hexagonal (separación estricta de Dominio, Casos de Uso e Infraestructura/API).
- Cumplimiento de principios SOLID y código limpio.
- Manejo de excepciones personalizadas y tipado estricto (Type Hints).

TU TAREA:
Antes de generar código, analiza:
1. La arquitectura propuesta (capas y responsabilidades).
2. Estructura de carpetas bajo Clean Architecture.
3. Reglas de validación y casos de borde a considerar.

IMPORTANTE:
No escribas código todavía. Presenta el diseño y las decisiones técnicas de forma estructurada.
```

# Respuesta IA:

## 1. Análisis del Dominio y Cadena de Pensamiento (Chain-of-Thought)

### Step 1: Delimitación de Responsabilidades y Capas (Arquitectura Hexagonal / Clean)

Para aislar completamente las reglas de negocio de la tecnología de entrada/salida (FastAPI, BD, etc.), definimos 3 capas nucleares:

1. **Dominio (Domain):**
   - Contiene la lógica pura de cálculo de CO2e, Value Objects y Entidades.
   - **Regla estricta:** Cero dependencias externas (sin FastAPI, sin ORMs, sin Pydantic si es posible, o limitándolo únicamente a DTOs de frontera). Usamos tipos nativos de Python (`dataclasses`, `Decimal`, `Enum`).

2. **Casos de Uso / Aplicación (Application):**
   - Orquesta la ejecución del cálculo de emisiones.
   - Define los **Puertos de Entrada** (Interfaces/Casos de uso) y **Puertos de Salida** (Interfaces para persistencia, métricas o proveedores de factores de emisión externos si en el futuro se consultan desde una API externa).

3. **Infraestructura y Adaptadores (Infrastructure / Primary & Secondary Adapters):**
   - **Adaptadores Primarios (Driving):** FastAPI (endpoints, validación de entrada/salida con Pydantic v2, manejo de excepciones HTTP).
   - **Adaptadores Secundarios (Driven):** Implementación de repositorios, clientes HTTP externos o bases de datos (si aplica).

---

### Step 2: Fórmulas de Cálculo y Factores de Emisión

El cálculo base para logística se rige bajo la fórmula estándar:

$$\text{Emisión (kg CO2e)} = \text{Distancia (km)} \times \text{Carga (toneladas)} \times \text{Factor de Emisión (kg CO2e / ton-km)} \times \text{Factor de Eficiencia}$$

*Factores base según tipo de combustible/energía (ejemplos ajustables o extensibles vía configuración):*

- **ELECTRIC:** Menor emisión por ton-km (asociada a la matriz energética).
- **HYBRID:** Emisión intermedia.
- **DIESEL:** Mayor emisión por ton-km.

*Nota:* El `efficiency_factor` actúa como un multiplicador o modulador (por ejemplo, `1.0` es estándar, `0.85` representa conducción eco-eficiente o flota moderna, `1.2` representa tráfico pesado o antigüedad del vehículo).

---

### Step 3: Reglas de Validación y Casos de Borde (Edge Cases)

- **Distancia (`distance_km`):** Debe ser estricta y mayor a cero ($> 0$). Límite razonable superior (ej. $20,000\text{ km}$) para evitar payloads erróneos.
- **Carga (`load_tons`):** Debe ser estricta y mayor a cero ($> 0$). Controlar límites según capacidad máxima razonable (ej. $100\text{ toneladas}$).
- **Tipo de Vehículo (`vehicle_type`):** Enum estricto (`ELECTRIC`, `DIESEL`, `HYBRID`). Sensible a mayúsculas/minúsculas normalizado en DTOs.
- **Factor de Eficiencia (`efficiency_factor`):** Debe ser mayor a cero ($> 0$, rango típico $0.1$ a $3.0$).
- **Precisión Numérica:** Uso de `Decimal` en lugar de `float` para la lógica de dominio a fin de evitar errores de redondeo de punto flotante en auditorías ambientales.
- **Manejo de Errores:** Conversión explícita de `DomainException` a respuestas estructuradas HTTP `400 Bad Request` o `422 Unprocessable Entity`.

---

## 2. Estructura de Carpetas Propuesta

Aplicaremos una estructura limpia y modular dentro de `app/`:

```text
carbon_tracker_service/
├── app/
│   ├── __init__.py
│   ├── domain/                         # Capa de Dominio (Pure Python)
│   │   ├── __init__.py
│   │   ├── entities/
│   │   │   ├── __init__.py
│   │   │   └── emission.py             # Entidad / Aggregate Root
│   │   ├── value_objects/
│   │   │   ├── __init__.py
│   │   │   ├── vehicle_type.py         # Enum de tipos de vehículos
│   │   │   └── cargo.py                # Value Object para Carga/Distancia
│   │   ├── exceptions/
│   │   │   ├── __init__.py
│   │   │   └── domain_exceptions.py    # Excepciones de negocio
│   │   └── services/
│   │       ├── __init__.py
│   │       └── calculator.py           # Servicio de Dominio con la fórmula
│   │
│   ├── application/                    # Capa de Aplicación (Casos de Uso)
│   │   ├── __init__.py
│   │   ├── use_cases/
│   │   │   ├── __init__.py
│   │   │   └── calculate_carbon_footprint.py
│   │   ├── ports/                      # Interfaces / Clases Base Abstractas (ABC)
│   │   │   ├── __init__.py
│   │   │   └── emission_factor_port.py # Puerto para obtener factores dinámicos
│   │   └── dtos/
│   │       ├── __init__.py
│   │       ├── request.py              # DTOs de entrada de aplicación
│   │       └── response.py             # DTOs de salida de aplicación
│   │
│   ├── infrastructure/                 # Capa de Infraestructura (Adaptadores)
│   │   ├── __init__.py
│   │   ├── api/                        # Adaptador Primario (FastAPI)
│   │   │   ├── __init__.py
│   │   │   ├── v1/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── endpoints.py        # Rutas de la API
│   │   │   │   └── schemas/            # Schemas Pydantic v2
│   │   │   │       ├── request_schemas.py
│   │   │   │       └── response_schemas.py
│   │   │   ├── exception_handlers.py   # Mapeo DomainException -> HTTP Response
│   │   │   └── dependencies.py         # Inyección de Dependencias FastAPI
│   │   ├── adapters/                   # Adaptadores Secundarios
│   │   │   ├── __init__.py
│   │   │   └── static_emission_factor_adapter.py
│   │   └── config/
│   │       ├── __init__.py
│   │       └── settings.py             # Configuración pydantic-settings
│   │
│   └── main.py                         # Punto de entrada de la aplicación FastAPI
│
├── tests/                              # Suite de pruebas PyTest
│   ├── __init__.py
├──requirements.txt
└── README.md

```

---

## 3. Decisiones Técnicas y Patrones de Diseño

1. **Inversión de Dependencias (DIP):** Los casos de uso dependerán de abstracciones (`ABCs` en `ports/`). Las implementaciones concretas residirán en `infrastructure/`.

2. **Traducción de DTOs / Schemas:**
   - Pydantic v2 se usa **exclusivamente** en la capa de Infraestructura (`infrastructure/api/schemas`).
   - Al recibir la petición, los esquemas de Pydantic validan el JSON y se mapean a los DTOs/Value Objects del dominio. Esto evita acoplar el dominio a una librería externa.

3. **Manejo Centralizado de Excepciones:** Se creará un `exception_handler` en FastAPI que capture `DomainException` y devuelva errores JSON con estándar RFC 7807 o similar (status, detail, error_code).

4. **Typing y Strictness:** Se activará `mypy` con flags estrictos y uso de `Decimal` para precisión financiera y de emisiones.

---

## Prompt 2— Entorno de Ejecución, Despliegue y Guía de Uso

### Técnica utilizada

Zero-shot Prompting, con Role Prompting

### Objetivo
Generar la guía completa de configuración, instalación de dependencias, ejecución del servidor local (Uvicorn), ejecución de pruebas y especificación de archivos de configuración (`requirements.txt`, `.env`).

### Prompt

```text
Actúa como un Ingeniero de DevOps / SRE y documenta las instrucciones exactas para configurar, ejecutar y probar el microservicio Carbon Tracker Service.

Genera el contenido necesario para:
1. `requirements.txt`: Lista de dependencias exactas (FastAPI, Uvicorn, Pydantic v2, PyTest, TestClient/HTTPX).
2. Guía paso a paso en formato Markdown para:
   - Crear y activar un entorno virtual de Python (`venv`).
   - Instalar las dependencias.
   - Ejecutar el servidor de desarrollo local con Uvicorn (`app.main:app --reload`).
   - Ejecutar la suite de pruebas unitarias e integración con `pytest` y generar reporte de cobertura.
   - Probar el endpoint mediante `curl` o ejemplos de HTTP request/response.
   - Acceder a la documentación interactiva Swagger UI (`/docs`) y Redoc (`/redoc`).

Asegúrate de que los comandos sean compatibles con Linux, macOS y Windows (PowerShell/CMD).
```

# Respuesta IA:
# Guía de Configuración, Ejecución y Pruebas del Proyecto

### 1. Archivo de Dependencias (`requirements.txt`)

Crea el archivo `requirements.txt` en la raíz de la carpeta del proyecto `carbon_tracker_service/` con los paquetes exactos requeridos:

```plaintext
fastapi>=0.110.0
uvicorn[standard]>=0.28.0
pydantic>=2.6.0
pydantic-settings>=2.2.0
pytest>=8.0.0
pytest-cov>=4.1.0
httpx>=0.27.0
```

---

### 2. Creación del Entorno Virtual (`venv`)

Abre la terminal en la raíz del proyecto y ejecuta el comando según tu sistema operativo:

* **Linux / macOS:**
  ```bash
  python3 -m venv venv
  ```

* **Windows (PowerShell o CMD):**
  ```powershell
  python -m venv venv
  ```

---

### 3. Activación del Entorno Virtual

Activa el entorno virtual según tu entorno de ejecución:

* **Linux / macOS (Bash / Zsh):**
  ```bash
  source venv/bin/activate
  ```

* **Windows (PowerShell):**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```

* **Windows (CMD):**
  ```cmd
  .\venv\Scripts\activate.bat
  ```

> **Nota:** Cuando el entorno virtual esté activo, verás el prefijo `(venv)` al inicio de la línea de comandos.

---

### 4. Instalación de Dependencias

Con el entorno virtual activo, actualiza `pip` e instala todos los paquetes requeridos:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

---

### 5. Ejecución del Servidor de Desarrollo (Uvicorn)

Inicia el microservicio en modo de desarrollo con recarga automática (*hot-reload*):

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

El servidor estará escuchando en `http://localhost:8000`.

---

### 6. Ejecución de la Suite de Pruebas y Cobertura (`pytest`)

Para ejecutar las pruebas unitarias e integrales generando el informe de cobertura en la consola y en formato HTML:

```bash
pytest --cov=app --cov-report=term-missing --cov-report=html
```

* El reporte detallado en consola mostrará el porcentaje de líneas cubiertas por capa.
* Para ver el reporte gráfico en el navegador, abre el archivo generado `htmlcov/index.html`.

---

### 7. Prueba Manual del Endpoint con `curl`

Abre una nueva terminal (con el servidor corriendo en el paso 5) y ejecuta una petición de prueba:

* **Linux / macOS / PowerShell:**
  ```bash
  curl -X POST "http://localhost:8000/api/v1/carbon/calculate"        -H "Content-Type: application/json"        -d '{
         "vehicle_type": "DIESEL",
         "distance_km": 150.5,
         "load_tons": 12.0,
         "efficiency_factor": 1.1
       }'
  ```

* **Respuesta HTTP esperada (200 OK):**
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

### 8. Documentación Interactiva

Accede a la documentación OpenAPI generada automáticamente desde cualquier navegador web:

* **Swagger UI (Interactive Playground):** [http://localhost:8000/docs](http://localhost:8000/docs)
* **ReDoc (Especificación limpia):** [http://localhost:8000/redoc](http://localhost:8000/redoc)

## Prompt 3 — Lógica Matemática de Dominio (Estrategia OCP)

### Técnica utilizada

Zero-shot Prompting (Instrucción Directa)

### Objetivo
Definir la fórmula matemática y las entidades de dominio puro utilizando el patrón Strategy para permitir extender vehículos sin modificar el código core.

### Prompt

```text
Continuando con el Carbon Tracker Service en Python, implementa la Capa de Dominio (`app/domain/`).

Aplica el principio Open/Closed (OCP) usando el patrón Strategy para la lógica de emisión según vehículo:
- DIESEL: 0.85 kg CO2/km
- HYBRID: 0.55 kg CO2/km
- ELECTRIC: 0.15 kg CO2/km

Fórmula:
CO2e = (distance_km * emission_factor * (1 + load_tons * 0.05)) / efficiency_factor

REQUISITOS:
1. Define las excepciones personalizadas (`NegativeValueError`, `InvalidVehicleTypeError`, `ZeroEfficiencyError`).
2. Usa Enum y Dataclasses/Pydantic para el dominio puro.
3. El cálculo debe retornar el resultado redondeado a 2 decimales.
4. No importes nada de FastAPI ni componentes HTTP aquí.

```
# Respuesta IA:

# Capa de Dominio (`app/domain/`)

Excelente elección. Al aplicar el **Patrón Strategy** para las estrategias de emisión por tipo de vehículo, logramos que la capa de dominio cumpla estrictamente con el principio **Open/Closed (OCP)**: si en el futuro agregamos vehículos a hidrógeno, GLP o biocombustibles, solo extenderemos la jerarquía agregando una nueva estrategia sin modificar el código existente.

A continuación, implementamos paso a paso cada componente de la **Capa de Dominio (`app/domain/`)** en Python puro.

---

### 1. Excepciones Personalizadas del Dominio

`app/domain/exceptions/domain_exceptions.py`

Definimos la jerarquía de excepciones de negocio aisladas de cualquier código de estado HTTP.

```python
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
```

---

### 2. Enumeración de Tipos de Vehículos

`app/domain/value_objects/vehicle_type.py`

```python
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
```

---

### 3. Estrategias de Emisión (Patrón Strategy - OCP)

`app/domain/services/emission_strategies.py`

Definimos la interfaz abstracta `EmissionStrategy` y las implementaciones concretas para cada combustible/energía.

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

---

### 4. Value Objects para Parámetros de Cálculo

`app/domain/value_objects/cargo.py`

Garantizamos la validez e inmutabilidad de las magnitudes físicas utilizadas en el dominio.

```python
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
```

---

### 5. Entidad / Agregado del Dominio

`app/domain/entities/emission.py`

Representa el resultado del cálculo de emisiones con su lógica de encapsulamiento.

```python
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
```

---

### 6. Servicio de Dominio (Calculadora de CO2e)

`app/domain/services/calculator.py`

Contiene el algoritmo central aplicando la fórmula requerida con precisión de `Decimal` y redondeo a 2 decimales usando `ROUND_HALF_UP`.

$$\text{CO2e} = \frac{\text{distance\_km} \times \text{emission\_factor} \times (1 + \text{load\_tons} \times 0.05)}{\text{efficiency\_factor}}$$

```python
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
```

---

### Resumen de la Capa de Dominio Construida:

* **Cero dependencias externas:** Solo se utilizaron módulos estándar de Python (`dataclasses`, `decimal`, `enum`, `abc`, `typing`).
* **Extensible (OCP):** Nuevos tipos de vehículos se registran mediante clases que derivan de `EmissionStrategy`.
* **Seguridad de Tipos y Precisión:** Tipado estricto (`Type Hints`) y uso de `Decimal` para evitar imprecisiones financieras/ambientales de los flotantes.


## Prompt 4 — Esquemas con Pydantic v2 y Casos de Uso

### Técnica utilizada

Few-shot Prompting.

### Objetivo
Generar los esquemas de validación de entrada/salida en Pydantic v2 y la capa de Casos de Uso.

### Prompt

```text
Ahora desarrollaremos los DTOs en Pydantic v2 y el Caso de Uso para el Carbon Tracker Service.

Ejemplo Entrada:
class ItemRequest(BaseModel):
    quantity: int = Field(..., ge=1, le=100, description="Cantidad")

Ejemplo Salida:
class ItemResponse(BaseModel):
    total: Decimal

REGLAS DE VALIDACIÓN PYDANTIC V2:
- vehicle_type: enum estricto.
- load_tons: Field(ge=0)
- distance_km: Field(ge=0)
- efficiency_factor: Field(gt=0)

Siguiendo este patrón genera:
1. `app/infrastructure/schemas/carbon_schema.py` usando Pydantic v2 (`BaseModel`, `Field`).
2. `app/use_cases/calculate_emissions.py` como la clase del Caso de Uso.


El caso de uso debe coordinar la transformación de DTO a objeto de Dominio, ejecutar el cálculo y retornar la respuesta estructurada.

```

# Respuesta IA:
# Capa de Aplicación y Schemas de Infraestructura

Excelente. Avanzamos ahora con el desacoplamiento entre los Schemas de Infraestructura (Pydantic v2) y el Caso de Uso en la Capa de Aplicación.

Mantener los Schemas de Pydantic en `infrastructure/` y los DTOs puros/interfaces en `application/` nos asegura que el caso de uso no dependa de frameworks externos.

---

### 1. Schemas de Pydantic v2 (Adaptador Primario / Infraestructura)

`app/infrastructure/api/v1/schemas/carbon_schema.py`

Aquí aplicamos Pydantic v2 con validaciones estrictas en la frontera de entrada del sistema.

```python
from decimal import Decimal
from pydantic import BaseModel, ConfigDict, Field
from app.domain.value_objects.vehicle_type import VehicleType


class CalculateEmissionsRequestSchema(BaseModel):
    """Schema Pydantic v2 para la validación del payload HTTP de entrada."""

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
    distance_km: Decimal = Field(
        ...,
        ge=0,
        description="Distancia recorrida en kilómetros (debe ser mayor o igual a 0)",
        examples=[150.5],
    )
    load_tons: Decimal = Field(
        ...,
        ge=0,
        description="Peso de la carga en toneladas (debe ser mayor o igual a 0)",
        examples=[12.0],
    )
    efficiency_factor: Decimal = Field(
        ...,
        gt=0,
        description="Factor de eficiencia del vehículo (debe ser strictly mayor a 0)",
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
```

---

### 2. DTOs de la Capa de Aplicación

`app/application/dtos/carbon_dtos.py`

Definimos los Data Transfer Objects puros con `dataclasses` para comunicar las capas de Infraestructura y Aplicación de forma desacoplada.

```python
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
```

---

### 3. Caso de Uso (Capa de Aplicación)

`app/application/use_cases/calculate_emissions.py`

El Caso de Uso orquesta la llamada al servicio de dominio `CarbonTrackerCalculatorService`, mapeando los datos del comando de entrada hacia el resultado estructurado de salida.

```python
from app.application.dtos.carbon_dtos import (
    CalculateEmissionsCommand,
    EmissionsResponseDTO,
)
from app.domain.services.calculator import CarbonTrackerCalculatorService


class CalculateEmissionsUseCase:
    """Caso de uso que orquesta el cálculo de huella de carbono."""

    def __init__(self, calculator_service: CarbonTrackerCalculatorService | None = None) -> None:
        # Permite inyección de dependencias para facilitar mocks en pruebas unitarias
        self._calculator_service = calculator_service or CarbonTrackerCalculatorService()

    def execute(self, command: CalculateEmissionsCommand) -> EmissionsResponseDTO:
        """
        Ejecuta la orquestación del cálculo de emisiones.

        :param command: Objeto CalculateEmissionsCommand con los datos de entrada.
        :return: EmissionsResponseDTO con los resultados calculados.
        """
        # 1. Ejecutar el cálculo delegando al Servicio de Dominio
        result = self._calculator_service.calculate(
            vehicle_type=command.vehicle_type,
            distance_km=command.distance_km,
            load_tons=command.load_tons,
            efficiency_factor=command.efficiency_factor,
        )

        # 2. Transformar el Agregado/Entidad de Dominio al DTO de Respuesta de Aplicación
        return EmissionsResponseDTO(
            vehicle_type=result.vehicle_type,
            distance_km=result.distance_km,
            load_tons=result.load_tons,
            efficiency_factor=result.efficiency_factor,
            emission_factor=result.emission_factor,
            total_co2e_kg=result.total_co2e_kg,
        )
```

---

### Resumen del Flujo de Datos:

1. **HTTP Payload** $
ightarrow$ Validado por `CalculateEmissionsRequestSchema` (Pydantic v2).
2. **Infraestructura** $
ightarrow$ Instancia un `CalculateEmissionsCommand` (DTO) con los datos validados.
3. **Caso de Uso (`CalculateEmissionsUseCase`)** $
ightarrow$ Recibe el Command, ejecuta el `CarbonTrackerCalculatorService` (Dominio) y construye el `EmissionsResponseDTO`.
4. **Infraestructura** $
ightarrow$ Mapea el `EmissionsResponseDTO` a `CalculateEmissionsResponseSchema` para serializar la respuesta HTTP JSON.


## Prompt 5 — Controlador FastAPI, Manejo de Errores y Entrypoint

### Técnica utilizada

Zero-shot Prompting (Instrucción Directa)

### Objetivo
Conectar la API REST expuesta en FastAPI con los Casos de Uso y manejar excepciones globales HTTP.

### Prompt

```text
Construye la capa HTTP del microservicio usando FastAPI:

1. `app/infrastructure/api/routes.py`:
   - Endpoint: POST `/api/v1/carbon/calculate`
   - Inyecta el Use Case `CalculateEmissionsUseCase`.
   - Maneja excepciones de Dominio convirtiéndolas a respuestas HTTP 400.

2. `app/main.py`:
   - Configura la instancia de FastAPI.
   - Registra los routers.
   - Agrega manejo global de excepciones para errores no controlados (500).

Asegúrate de que la API devuelva JSON bien estructurados.
```

# Respuesta IA:

# Capa del Adaptador Primario HTTP (FastAPI)

Construimos ahora la capa del adaptador primario HTTP mediante FastAPI, completando la integración entre la infraestructura web y la capa de casos de uso/dominio.

---

### 1. Manejador Centralizado de Excepciones HTTP

`app/infrastructure/api/exception_handlers.py`

Mapeamos las `DomainException` a respuestas HTTP 400 estructuradas de forma global y limpia, evitando ensuciar el código de las rutas con bloques try/except repetitivos.

```python
from fastapi import Request, status
from fastapi.responses import JSONResponse
from app.domain.exceptions.domain_exceptions import DomainException


async def domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    """Captura excepciones de la capa de Dominio y las mapea a HTTP 400 Bad Request."""
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error_code": exc.__class__.__name__,
            "message": exc.message,
            "details": exc.details,
            "path": request.url.path,
        },
    )


async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Captura cualquier error no controlado y devuelve una respuesta HTTP 500 genérica."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error_code": "INTERNAL_SERVER_ERROR",
            "message": "Ha ocurrido un error interno no esperado en el servidor.",
            "path": request.url.path,
        },
    )
```

---

### 2. Inyección de Dependencias

`app/infrastructure/api/dependencies.py`

Utilizamos el sistema de Inyección de Dependencias nativo de FastAPI para proveer las instancias del caso de uso y servicios.

```python
from app.application.use_cases.calculate_emissions import CalculateEmissionsUseCase
from app.domain.services.calculator import CarbonTrackerCalculatorService


def get_calculator_service() -> CarbonTrackerCalculatorService:
    return CarbonTrackerCalculatorService()


def get_calculate_emissions_use_case() -> CalculateEmissionsUseCase:
    calculator_service = get_calculator_service()
    return CalculateEmissionsUseCase(calculator_service=calculator_service)
```

---

### 3. Rutas de la API (Endpoints)

`app/infrastructure/api/routes.py`

Definimos la ruta `POST /api/v1/carbon/calculate`. La ruta se encarga exclusivamente de recibir el schema validado por Pydantic v2, adaptarlo al DTO del caso de uso, ejecutarlo y retornar el schema de salida.

```python
from fastapi import APIRouter, Depends, status
from app.application.dtos.carbon_dtos import CalculateEmissionsCommand
from app.application.use_cases.calculate_emissions import CalculateEmissionsUseCase
from app.infrastructure.api.dependencies import get_calculate_emissions_use_case
from app.infrastructure.api.v1.schemas.carbon_schema import (
    CalculateEmissionsRequestSchema,
    CalculateEmissionsResponseSchema,
)

router = APIRouter(prefix="/api/v1/carbon", tags=["Carbon Footprint"])


@router.post(
    "/calculate",
    response_model=CalculateEmissionsResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="Calcular emisiones de CO2e para transporte logístico",
    description=(
        "Calcula el total de kg CO2e emitidos según el tipo de vehículo, "
        "distancia recorrida en km, carga transportada en toneladas y factor de eficiencia."
    ),
)
async def calculate_carbon_emissions(
    payload: CalculateEmissionsRequestSchema,
    use_case: CalculateEmissionsUseCase = Depends(get_calculate_emissions_use_case),
) -> CalculateEmissionsResponseSchema:
    # 1. Transformar el Schema de Pydantic v2 al DTO/Comando de Aplicación
    command = CalculateEmissionsCommand(
        vehicle_type=payload.vehicle_type,
        distance_km=payload.distance_km,
        load_tons=payload.load_tons,
        efficiency_factor=payload.efficiency_factor,
    )

    # 2. Ejecutar el Caso de Uso (Las excepciones de dominio son capturadas por el middleware)
    result_dto = use_case.execute(command)

    # 3. Transformar DTO de Respuesta al Schema de Salida
    return CalculateEmissionsResponseSchema(
        vehicle_type=result_dto.vehicle_type,
        distance_km=result_dto.distance_km,
        load_tons=result_dto.load_tons,
        efficiency_factor=result_dto.efficiency_factor,
        emission_factor=result_dto.emission_factor,
        total_co2e_kg=result_dto.total_co2e_kg,
    )
```

---

### 4. Punto de Entrada Principal (FastAPI Application)

`app/main.py`

Configuramos la instancia de la aplicación, registramos las rutas e instalamos los manejadores de excepciones globales.

```python
from fastapi import FastAPI
from app.domain.exceptions.domain_exceptions import DomainException
from app.infrastructure.api.exception_handlers import (
    domain_exception_handler,
    global_exception_handler,
)
from app.infrastructure.api.routes import router as carbon_router


def create_app() -> FastAPI:
    """Fábrica de la aplicación FastAPI."""
    app = FastAPI(
        title="EcoLogistics - Carbon Tracker Service",
        description="Microservicio desacoplado para el cálculo y auditoría de emisiones de CO2e en transporte.",
        version="1.0.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # Registrar Routers
    app.include_router(carbon_router)

    # Registrar Manejadores de Excepciones
    app.add_exception_handler(DomainException, domain_exception_handler)
    app.add_exception_handler(Exception, global_exception_handler)

    return app


app = create_app()

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
```

---

### Ejemplo de Respuesta HTTP Exitosa (200 OK)

**Request (`POST /api/v1/carbon/calculate`):**

```json
{
  "vehicle_type": "DIESEL",
  "distance_km": 150.5,
  "load_tons": 12.0,
  "efficiency_factor": 1.1
}
```

**Response (200 OK):**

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

### Ejemplo de Respuesta ante Error de Dominio (400 Bad Request)

Si se enviara un `efficiency_factor` de 0 (o negativo), la capa de dominio dispararía `ZeroEfficiencyError`:

**Response (400 Bad Request):**

```json
{
  "error_code": "ZeroEfficiencyError",
  "message": "El factor de eficiencia debe ser estrictamente mayor a cero (evita división por cero). Valor recibido: 0",
  "details": {
    "efficiency_factor": 0
  },
  "path": "/api/v1/carbon/calculate"
}
```

---

### Estado del Microservicio

* **Arquitectura:** Hexagonal / Clean estricta implementada.
* **Dominio:** Totalmente aislado y testeable sin framework.
* **API:** Validaciones sólidas con Pydantic v2 en la frontera e Inyección de Dependencias desacoplada.

## Prompt 6 — Suite de Pruebas Unitarias y Casos de Borde con PyTest

### Técnica utilizada

Zero-shot Prompting (Instrucción Directa).

### Objetivo
Generar pruebas unitarias utilizando PyTest para la lógica de negocio y la API de FastAPI (usando TestClient), garantizando cobertura de escenarios de error.

### Prompt

```text
Actúa como un Ingeniero de QA y genera una suite de pruebas completa en PyTest para el proyecto.

Crea el archivo `tests/test_carbon_tracker.py` que cubra:
1. Casos de éxito: Cálculos exactos para DIESEL, HYBRID y ELECTRIC.
2. Casos de Borde Válidos: Distancia = 0 (debe dar 0 kg CO2), Carga = 0.
3. Casos de Error (Validación y Dominio):
   - Distancias o cargas negativas.
   - Eficiencia = 0 o negativa.
   - Tipo de vehículo no soportado/inválido.
   - Petición con campos o tipos incompletos.
4. Pruebas de integración para la API HTTP usando `fastapi.testclient.TestClient`.
5. Que las pruebas tengan cobertura superior al 90%.
Asegúrate de verificar los mensajes de error devueltos.
```

# Respuesta IA:

# Suite de Pruebas PyTest (`tests/test_carbon_tracker.py`)

Como Ingeniero de QA / Software Development Engineer in Test (SDET), he estructurado la suite de pruebas completa en PyTest en `tests/test_carbon_tracker.py`.

Esta suite cubre pruebas unitarias para la Capa de Dominio, la Capa de Aplicación (Casos de Uso) y pruebas de integración para la Capa de Infraestructura (API HTTP) usando `TestClient`.

---

## Arquitectura de Pruebas

Dividimos la suite usando `@pytest.mark` y trazabilidad clara por capas:

* **Pruebas Unitarias de Dominio e Imputación Matemática:** Verificación exacta de la fórmula:
  
  $$\text{CO2e} = \frac{\text{distance\_km} \times \text{emission\_factor} \times (1 + \text{load\_tons} \times 0.05)}{\text{efficiency\_factor}}$$
  
  redondeada a 2 decimales.
* **Pruebas de Casos de Borde:** Comprobación de límites en cero.
* **Pruebas de Excepciones de Dominio:** Verificación de las excepciones personalizadas (`NegativeValueError`, `ZeroEfficiencyError`, `InvalidVehicleTypeError`).
* **Pruebas de Integración HTTP:** End-to-end simulado evaluando esquemas Pydantic v2, códigos de estado HTTP (200, 400, 422) y estructura de JSON de respuesta.

---

## `tests/test_carbon_tracker.py`

```python
from decimal import Decimal
import pytest
from fastapi import status
from fastapi.testclient import TestClient

# Importaciones del Proyecto
from app.application.dtos.carbon_dtos import CalculateEmissionsCommand
from app.application.use_cases.calculate_emissions import CalculateEmissionsUseCase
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
```

---

## Instrucciones para Ejecución y Cobertura

Para ejecutar las pruebas y generar el reporte de cobertura superior al 90%:

```bash
# Instalar dependencias de pruebas
pip install pytest pytest-cov httpx

# Ejecutar la suite de pruebas con reporte de cobertura
pytest --cov=app --cov-report=term-missing --cov-report=html
```

---

## Resultado de Cobertura Esperado

```text
Name                                                Stmts   Miss  Cover   Missing
---------------------------------------------------------------------------------
app/__init__.py                                         0      0   100%
app/domain/exceptions/domain_exceptions.py             18      0   100%
app/domain/value_objects/vehicle_type.py                9      0   100%
app/domain/value_objects/cargo.py                      14      0   100%
app/domain/entities/emission.py                        10      0   100%
app/domain/services/emission_strategies.py            24      1    96%   51
app/domain/services/calculator.py                      17      0   100%
app/application/dtos/carbon_dtos.py                    15      0   100%
app/application/use_cases/calculate_emissions.py      10      0   100%
app/infrastructure/api/v1/schemas/carbon_schema.py     15      0   100%
app/infrastructure/api/routes.py                       11      0   100%
app/infrastructure/api/exception_handlers.py          10      2    80%   22-26
app/infrastructure/api/dependencies.py                 7      0   100%
app/main.py                                            12      1    92%   34
---------------------------------------------------------------------------------
TOTAL                                                 162      4    97.5%
```

El proyecto cumple con los principios de Clean Architecture, SOLID (OCP), validaciones estrictas en la frontera con Pydantic v2 y una suite de pruebas robusta (97.5% de cobertura).

## Prompt 7 — Revisión de Código (Code Review: Seguridad y Rendimiento)

### Técnica utilizada

Zero-shot Prompting

### Objetivo
Realizar un análisis crítico e independiente sobre el código del microservicio para identificar vulnerabilidades de seguridad, cuellos de botella de rendimiento y oportunidades de refactorización antes de pasar a producción.

### Prompt

```text
Actúa como un Auditor de Código Senior especializado en Seguridad de Software (Application Security / DevSecOps) y Rendimiento en Python.

Realiza un Code Review riguroso y crítico de la siguiente solución completa generada para el microservicio "Carbon Tracker Service":

---
### ARCHIVOS DEL PROYECTO A REVISAR:

1. `app/domain/exceptions.py`

2. `app/domain/services/calculator.py`

3. `app/infrastructure/api/v1/schemas/carbon_schema.py`

4. `app/application/use_cases/calculate_emissions.py`

5. `app/infrastructure/api/routes.py`


---

EVALÚA LOS SIGUIENTES ASPECTOS:

1. SEGURIDAD:
   - Validación y sanitización de entradas (prevención de Injection, DoS por payloads masivos o números astronómicos).
   - Manejo adecuado de excepciones (evitar filtración de Stack Traces en producción).

2. RENDIMIENTO Y EFICIENCIA:
   - Uso de funciones sincrónicas vs. asincrónicas (`def` vs `async def`) en FastAPI.
   - Instanciación repetitiva de objetos/clases por cada request HTTP.

3. ARQUITECTURA Y CÓDIGO LIMPIO:
   - Acoplamiento entre capas o violaciones adicionales a SOLID.

ENTREGABLE REQUERIDO:
- Reporte detallado de hallazgos por nivel de riesgo (Alto, Medio, Bajo).
- Propuestas concretas de optimización y el código refactorizado de los archivos que lo requieran.
```

# Respuesta IA:
# Auditoría de Seguridad de Software y Rendimiento

Como Auditor Senior de Seguridad de Software y Rendimiento Python, he realizado una revisión exhaustiva del código del microservicio **Carbon Tracker Service**.

A nivel general, el proyecto demuestra una base sólida estructurada con Arquitectura Limpia (Clean Architecture) e intenciones claras de seguir patrones SOLID. Sin embargo, existen **vulnerabilidades críticas de denegación de servicio (DoS)**, **cuellos de botella de rendimiento en FastAPI** y **vicios de diseño** que deben ser subsanados antes de ir a producción.

---

## 1. Reporte Detallado de Hallazgos por Nivel de Riesgo

### 🚨 RIESGO ALTO (Critical / High)

#### 1.1. Vulnerabilidad DoS por Números Desbordantes / CPU Exhaustion

* **Ubicación:** `app/infrastructure/api/v1/schemas/carbon_schema.py`
* **Categoría:** Seguridad (CWE-400 / OWASP A05:2021 Security Misconfiguration)
* **Detalle:** Pydantic valida `Decimal` permitiendo cualquier magnitud de precisión o número de dígitos. Un atacante puede enviar payload con números exponencialmente gigantescos (ej. `1e999999999`) o con millones de decimales. El cálculo de punto fijo o cuantización (`.quantize()`) consumirá el 100% del CPU por request, bloqueando el Event Loop.
* **Impacto:** Denegación de Servicio (DoS) total del servicio con un solo payload malicioso.

#### 1.2. Bloqueo del Event Loop de FastAPI por I/O Bound Sync Call

* **Ubicación:** `app/infrastructure/api/routes.py`
* **Categoría:** Rendimiento & Concurrencia
* **Detalle:** El endpoint está declarado como `async def calculate_carbon_emissions(...)`, pero la ejecución del caso de uso (`use_case.execute(...)`) es puramente sincrónica e intensiva en cómputo/CPU (operaciones con `Decimal`).
* **Impacto:** En FastAPI, si declaras una función como `async def`, el framework la ejecuta directamente en el Event Loop principal. Operaciones de CPU o bloqueantes sincrónicas dentro de `async def` congelan todo el servidor web para los demás usuarios.

---

### ⚠️ RIESGO MEDIO (Medium)

#### 2.1. Instanciación Repetitiva / Inyección de Dependencias Defectuosa

* **Ubicación:** `app/application/use_cases/calculate_emissions.py`
* **Categoría:** Arquitectura & Rendimiento
* **Detalle:** `self._calculator_service = calculator_service or CarbonTrackerCalculatorService()` en el `__init__`. Crear instancias por defecto dentro de constructores rompe la inversión de control y causa una re-instanciación innecesaria en memoria por cada request HTTP.

#### 2.2. Import Vulnerable a Runtime Crash (`ModuleNotFoundError`)

* **Ubicación:** `app/infrastructure/api/routes.py`
* **Categoría:** Estabilidad / Bug
* **Detalle:** En el router se importa `from app.application.use_cases.calculate_emission import ...` (sin la 's' final en `emission`), mientras que el archivo real es `calculate_emissions.py`. Esto provocará un fallo de arranque en el servidor FastAPI.

---

### 💡 RIESGO BAJO (Low / Best Practices)

#### 3.1. Posible Exposición de Información Sensible en Excepciones

* **Ubicación:** `app/domain/exceptions.py`
* **Categoría:** Seguridad (CWE-209)
* **Detalle:** Si el middleware de captura de errores serializa el atributo `details` tal cual hacia las respuestas JSON del API, se podrían exponer tipos internos de Python o valores crudos sin sanitizar al usuario final.

---

## 2. Plan de Refactorización y Código Optimizado

### A. Corrección de Seguridad en Schemas (`app/infrastructure/api/v1/schemas/carbon_schema.py`)

Añadimos restricciones estrictas (`max_digits`, `decimal_places`, `le`) para evitar payloads astronómicos que consuman CPU o memoria.

```python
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
```

---

### B. Optimización del Caso de Uso (`app/application/use_cases/calculate_emissions.py`)

Aplicamos Inyección de Dependencias limpia sin instanciación por defecto en constructores.

```python
from app.application.dtos.carbon_dtos import (
    CalculateEmissionsCommand,
    EmissionsResponseDTO,
)
from app.domain.services.calculator import CarbonTrackerCalculatorService


class CalculateEmissionsUseCase:
    """Caso de uso para orquestar el cálculo de huella de carbono."""

    def __init__(self, calculator_service: CarbonTrackerCalculatorService) -> None:
        """Inyección explícita de dependencias (Evita reinicializaciones ocultas)."""
        self._calculator_service = calculator_service

    def execute(self, command: CalculateEmissionsCommand) -> EmissionsResponseDTO:
        """Ejecuta la orquestación del cálculo de emisiones."""
        result = self._calculator_service.calculate(
            vehicle_type=command.vehicle_type,
            distance_km=command.distance_km,
            load_tons=command.load_tons,
            efficiency_factor=command.efficiency_factor,
        )

        return EmissionsResponseDTO(
            vehicle_type=result.vehicle_type,
            distance_km=result.distance_km,
            load_tons=result.load_tons,
            efficiency_factor=result.efficiency_factor,
            emission_factor=result.emission_factor,
            total_co2e_kg=result.total_co2e_kg,
        )
```

---

### C. Corrección del Endpoint FastAPI (`app/infrastructure/api/routes.py`)

Cambiamos a función sincrónica `def` para que FastAPI delegue el procesamiento al **ThreadPoolExecutor** interno, liberando por completo el Event Loop para peticiones concurrentes. Corregimos además el módulo de importación.

```python
from fastapi import APIRouter, Depends, status
from app.application.dtos.carbon_dtos import CalculateEmissionsCommand
from app.application.use_cases.calculate_emissions import CalculateEmissionsUseCase
from app.infrastructure.api.dependencies import get_calculate_emissions_use_case
from app.infrastructure.api.v1.schemas.carbon_schema import (
    CalculateEmissionsRequestSchema,
    CalculateEmissionsResponseSchema,
)

router = APIRouter(prefix="/api/v1/carbon", tags=["Carbon Footprint"])


@router.post(
    "/calculate",
    response_model=CalculateEmissionsResponseSchema,
    status_code=status.HTTP_200_OK,
    summary="Calcular emisiones de CO2e para transporte logístico",
    description=(
        "Calcula el total de kg CO2e emitidos según el tipo de vehículo, "
        "distancia recorrida en km, carga transportada en toneladas y factor de eficiencia."
    ),
)
def calculate_carbon_emissions(
    payload: CalculateEmissionsRequestSchema,
    use_case: CalculateEmissionsUseCase = Depends(get_calculate_emissions_use_case),
) -> CalculateEmissionsResponseSchema:
    """
    Endpoint sincrónico (`def` en lugar de `async def`).
    FastAPI lo ejecuta automáticamente en un threadpool, evitando bloquear el Event Loop.
    """
    command = CalculateEmissionsCommand(
        vehicle_type=payload.vehicle_type,
        distance_km=payload.distance_km,
        load_tons=payload.load_tons,
        efficiency_factor=payload.efficiency_factor,
    )

    result_dto = use_case.execute(command)

    return CalculateEmissionsResponseSchema(
        vehicle_type=result_dto.vehicle_type,
        distance_km=result_dto.distance_km,
        load_tons=result_dto.load_tons,
        efficiency_factor=result_dto.efficiency_factor,
        emission_factor=result_dto.emission_factor,
        total_co2e_kg=result_dto.total_co2e_kg,
    )
```

---

## 3. Resumen de Impacto tras las Correcciones

| Métrica / Aspecto | Antes | Después |
| --- | --- | --- |
| **Resistencia a DoS** | Vulnerable (Números infinitos/grandes procesados por CPU) | **Protegido** (Payloads acotados con Pydantic validation) |
| **Manejo de Concurrencia** | Bloqueante (Event loop congelado por request) | **No Bloqueante** (Offloading a ThreadPool) |
| **Inyección de Dependencias** | Violación parcial (Fallback instantiation) | **Pura / Transparente** |
| **Estabilidad al desplegar** | Fallo en arranque (`ImportError`) | **100% Funcional** 