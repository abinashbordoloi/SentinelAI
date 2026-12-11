# SentinelAI

SentinelAI is an independent AI-powered computer diagnostics and hardware-aware inference platform.

The project combines software engineering, synthetic hardware telemetry, deterministic diagnostic analysis, and (in later milestones) optimized AI inference. It is developed independently using synthetic data and public documentation.

## Current technology stack

- **Python:** 3.12+
- **Data validation:** Pydantic 2
- **Testing:** Pytest
- **Build system:** Setuptools
- **Packaging:** `pyproject.toml`

## Project structure

```text
SentinelAI/
├── src/
│   └── sentinelai/
│       ├── detection/
│       │   ├── __init__.py
│       │   ├── engine.py
│       │   └── models.py
│       ├── ingestion/
│       │   ├── __init__.py
│       │   └── json_parser.py
│       ├── models/
│       │   ├── __init__.py
│       │   └── telemetry.py
│       └── pipeline/
│           ├── __init__.py
│           └── diagnostics.py
├── tests/
│   ├── test_detection.py
│   ├── test_diagnostics_pipeline.py
│   ├── test_json_parser.py
│   └── test_telemetry.py
├── pyproject.toml
└── requirements.txt
```

## Development setup (Windows PowerShell)

### 1. Create and activate a virtual environment

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, temporarily allow it for the current session:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

### 2. Install the project and development dependencies

```powershell
python -m pip install -r requirements.txt
```

### 3. Run tests and dependency checks

```powershell
python -m pytest -v
python -m pip check
git diff --check
```

## Telemetry input contract

The JSON file must contain a top-level array. Each object is independently validated as a `TelemetryEvent` with:

- `device_id`
- `device_type`
- `vendor`
- `metric_name`
- `metric_value`
- `unit`
- `timestamp`

Timestamps must include timezone information and are normalized to UTC. Invalid records are rejected individually; malformed JSON, unreadable files, and non-array top-level JSON raise `TelemetryFileError`.

## Deterministic anomaly detection

The initial rules operate on normalized percentage metrics. Rule identifiers and default thresholds are:

| Rule ID | Metric name | Warning | Critical | Trigger direction |
|---|---|---:|---:|---|
| `CPU-UTILIZATION-001` | `cpu_utilization` | >= 80% | >= 95% | Higher is worse |
| `MEMORY-UTILIZATION-001` | `memory_utilization` | >= 85% | >= 95% | Higher is worse |
| `STORAGE-HEALTH-001` | `storage_health` | <= 20% | <= 10% | Lower is worse |

These are **SentinelAI demonstration defaults**, not vendor-certified thresholds or hardware-health guarantees. They are configurable through `DetectionConfig`.

The storage rule currently interprets `storage_health` as a numeric health percentage from 0 to 100. It does not parse raw SMART attributes or categorical SMART status values. Supporting those formats requires a separately specified input contract and vendor/device-specific interpretation.

Recognized metrics must use the `%` unit and values from 0 through 100. An unsupported unit or out-of-range recognized metric becomes a structured detection error in the pipeline. Unrecognized metric names are ignored by this initial rule set.

Each finding includes a rule ID, severity, device ID, metric name, observed value, threshold, unit, timestamp, and explanatory message. CPU and memory findings trigger at or above their thresholds. Storage findings trigger at or below their thresholds. Critical is evaluated before warning so a single metric produces at most one finding.

## Running the diagnostic pipeline

```python
from sentinelai.pipeline import run_diagnostics

result = run_diagnostics("samples/telemetry.json")

print("Accepted:", result.accepted_count)
print("Rejected:", result.rejected_count)

for finding in result.findings:
    print(finding.rule_id, finding.severity.value, finding.message)

for error in result.detection_errors:
    print(error.record_number, error.message)
```

The pipeline preserves ingestion rejections, evaluates accepted records, and isolates metric-specific detection errors so one bad metric does not stop subsequent records. `DetectionError.record_number` refers to the original one-based position in the input JSON array.

## Current implementation status

### Completed

- Python project structure using a `src` layout.
- Pydantic-based immutable telemetry model.
- Device and vendor enumerations.
- Input validation and UTC timestamp normalization.
- JSON ingestion with individual record validation.
- Invalid-record isolation and structured rejection details.
- File-level JSON and read error handling.
- Deterministic CPU utilization, memory utilization, and storage health rules.
- Configurable warning and critical thresholds.
- Structured diagnostic findings.
- Integrated ingestion and detection pipeline.
- Unit, threshold-boundary, configuration, and pipeline tests.

### Planned

- Synthetic telemetry generator and representative sample dataset.
- More advanced temporal and cross-metric anomaly detection.
- Machine learning integration.
- ONNX Runtime and OpenVINO inference.
- Hardware-aware inference optimization.
- FastAPI service integration.
- Docker-based deployment and CI/CD.

## Development principles

- Modular and maintainable architecture.
- Strong input validation.
- Deterministic behavior where rule-based logic is used.
- Automated tests and reproducible development.
- Hardware-independent development using synthetic data and public documentation.
