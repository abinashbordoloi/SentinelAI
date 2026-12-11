import json

from sentinelai.detection.engine import AnomalyDetector
from sentinelai.pipeline.diagnostics import run_diagnostics


def record(metric_name, value, unit="%"):
    return {
        "device_id": "DEVICE-001",
        "device_type": "CPU",
        "vendor": "INTEL",
        "metric_name": metric_name,
        "metric_value": value,
        "unit": unit,
        "timestamp": "2026-12-10T12:00:00Z",
    }


def test_pipeline_ingests_and_detects_findings(tmp_path):
    path = tmp_path / "telemetry.json"
    path.write_text(
        json.dumps(
            [
                record("cpu_utilization", 98),
                record("memory_utilization", 90),
                record("storage_health", 50),
            ]
        ),
        encoding="utf-8",
    )

    result = run_diagnostics(path)

    assert result.accepted_count == 3
    assert result.rejected_count == 0
    assert len(result.findings) == 2
    assert result.detection_errors == ()


def test_pipeline_keeps_ingestion_rejections_and_continues(tmp_path):
    invalid = record("cpu_utilization", 90)
    invalid["vendor"] = "NOT_A_VENDOR"
    path = tmp_path / "telemetry.json"
    path.write_text(
        json.dumps([invalid, record("cpu_utilization", 98)]),
        encoding="utf-8",
    )

    result = run_diagnostics(path)

    assert result.accepted_count == 1
    assert result.rejected_count == 1
    assert len(result.findings) == 1


def test_pipeline_isolates_detection_semantic_errors(tmp_path):
    path = tmp_path / "telemetry.json"
    path.write_text(
        json.dumps(
            [
                record("cpu_utilization", 90, "Celsius"),
                record("memory_utilization", 98),
            ]
        ),
        encoding="utf-8",
    )

    result = run_diagnostics(path, detector=AnomalyDetector())

    assert len(result.findings) == 1
    assert len(result.detection_errors) == 1
    assert result.detection_errors[0].record_number == 1
    assert "requires unit" in result.detection_errors[0].message


def test_pipeline_detection_error_uses_original_source_record_number(tmp_path):
    invalid = record("cpu_utilization", 90)
    invalid["vendor"] = "NOT_A_VENDOR"
    path = tmp_path / "telemetry.json"
    path.write_text(
        json.dumps(
            [
                invalid,
                record("cpu_utilization", 90, "Celsius"),
            ]
        ),
        encoding="utf-8",
    )

    result = run_diagnostics(path)

    assert result.rejected_count == 1
    assert len(result.detection_errors) == 1
    assert result.detection_errors[0].record_number == 2
