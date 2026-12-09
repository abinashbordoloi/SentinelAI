# SentinelAI

SentinelAI is an independent AI-powered computer diagnostics and hardware-aware inference platform.

The project aims to combine software engineering, hardware telemetry, diagnostic analysis, and optimized AI inference into a modular platform.

The project is being developed incrementally, starting with a reliable Python foundation and validated telemetry data models.

## Current Technology Stack

- **Python:** 3.12
- **Data validation:** Pydantic 2
- **Testing:** Pytest
- **Build system:** Setuptools
- **Packaging:** `pyproject.toml`

## Project Structure

```text
SentinelAI/
├── src/
│   └── sentinelai/
│       ├── __init__.py
│       └── models/
│           ├── __init__.py
│           └── telemetry.py
├── tests/
│   └── test_telemetry.py
├── .gitignore
├── pyproject.toml
├── requirements.txt
└── README.md
```

## Development Setup

### 1. Clone the repository

```powershell
git clone <repository-url>
cd SentinelAI
```

### 2. Create a virtual environment

```powershell
py -3.12 -m venv .venv
```

### 3. Activate the virtual environment

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can temporarily allow it for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### 4. Install the project and development dependencies

```powershell
python -m pip install -r requirements.txt
```

This installs SentinelAI in editable mode along with its development dependencies.

### 5. Run automated tests

```powershell
python -m pytest -v
```

### 6. Verify installed dependencies

```powershell
python -m pip check
```

## Current Implementation Status

### Completed

- Python project structure using a `src` layout.
- Python virtual environment setup.
- Git initialization and project hygiene.
- Pydantic-based hardware telemetry data model.
- Device and vendor enumerations.
- Timestamp validation and UTC normalization.
- Rejection of invalid measurements such as NaN and infinity.
- Automated unit tests covering validation and edge cases.
- Editable package installation and dependency configuration.

### In Progress

- Synthetic hardware telemetry generation.
- Telemetry ingestion and processing pipeline.
- Metric-specific validation and diagnostic rules.

### Planned

- Hardware diagnostic analysis.
- Machine learning integration.
- ONNX Runtime and OpenVINO inference.
- Hardware-aware inference optimization.
- FastAPI service integration.
- Docker-based deployment and CI/CD.

## Development Principles

- Modular and maintainable architecture.
- Strong input validation.
- Automated testing.
- Reproducible development environments.
- Hardware-independent development using synthetic data and public documentation.
