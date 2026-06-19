# Contract Risk Analyzer

Servicio en **FastAPI + LangChain** que analiza contratos y devuelve:

- Extracción de cláusulas
- Detección de riesgos (catálogo propio)
- Identificación de obligaciones
- Nivel de riesgo agregado (cálculo **determinista**, no del LLM)
- Detección de contradicciones
- Resumen ejecutivo

El servicio es **stateless** (sin persistencia) y soporta proveedores LLM
**intercambiables** (OpenAI, Anthropic, Groq) mediante una sola variable de entorno.

## Arquitectura

```
app/
├── api/v1/            # Routers y endpoints (solo orquestan)
├── chains/           # Cadenas LCEL con salida estructurada
├── core/             # Config, logging JSON, excepciones
├── domain/           # Catálogo de riesgos y primitivas de scoring
├── infrastructure/   # Proveedores LLM intercambiables (el "enchufe")
├── prompts/          # Prompts versionados
├── schemas/          # Modelos Pydantic
└── services/         # document, analysis (orquestación), risk_scoring
```

## Requisitos

- Python >= 3.11
- [`uv`](https://docs.astral.sh/uv/)

## Instalación

```bash
uv sync --extra dev
```

## Configuración

Copia `.env.example` a `.env` y ajusta los valores:

```bash
cp .env.example .env
```

Cambia de proveedor con una sola variable:

```env
LLM_PROVIDER=groq      # openai | anthropic | groq
GROQ_API_KEY=...
```

## Ejecución

```bash
uv run uvicorn app.main:app --reload
```

- Docs: `http://localhost:8000/docs`
- Health: `http://localhost:8000/health`

## Endpoints

| Método | Ruta | Descripción |
|--------|------|-------------|
| POST | `/v1/contracts/analyze` | Sube archivo (`.pdf`, `.docx`, `.txt`) |
| POST | `/v1/contracts/analyze-text` | Envía texto plano en JSON |
| GET | `/health` | Healthcheck |

Ejemplo:

```bash
curl -X POST http://localhost:8000/v1/contracts/analyze-text \
  -H "Content-Type: application/json" \
  -d '{"text": "El proveedor entregará...", "language": "es"}'
```

## Cómo añadir un proveedor LLM nuevo

1. Implementa una clase en `app/infrastructure/llm/provider.py` que herede de
   `LLMProvider` y construya un `BaseChatModel`.
2. Regístrala en `_PROVIDER_REGISTRY` (`app/infrastructure/llm/factory.py`).
3. Añade su nombre al enum `LLMProviderName` y sus credenciales en `Settings`.

## Tests

```bash
uv run pytest
```

Los tests **mockean el LLM**: no se realizan llamadas reales.

## Docker

```bash
docker build -t contract-risk-analyzer .
docker run --rm -p 8000:8000 --env-file .env contract-risk-analyzer
```
