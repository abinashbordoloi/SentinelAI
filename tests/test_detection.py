from datetime import datetime, timezone

import pytest

from sentinelai.detection.engine import AnomalyDetector
from sentinelai.detection.models import (
    DetectionConfig,
    DetectionSeverity,
    MetricUnitError,
)
from sentinelai.models.telemetry import DeviceType, TelemetryEvent, Vendor


def event(metric_name: str, value: float, unit: str = "%") -> TelemetryEvent:
    device_type = (
        DeviceType.STORAGE if metric_name == "storage_health" else DeviceType.CPU
    )
    return TelemetryEvent(
        device_id="DEVICE-001",
        device_type=device_type,
        vendor=Vendor.OTHER,
        metric_name=metric_name,
        metric_value=value,
        unit=unit,
        timestamp=datetime(2026, 12, 10, tzinfo=timezone.utc),
    )


@pytest.mark.parametrize(
    ("metric", "value", "expected_severity", "expected_threshold"),
    [
        ("cpu_utilization", 80.0, DetectionSeverity.WARNING, 80.0),
        ("cpu_utilization", 94.9, DetectionSeverity.WARNING, 80.0),
        ("cpu_utilization", 95.0, DetectionSeverity.CRITICAL, 95.0),
        ("memory_utilization", 85.0, DetectionSeverity.WARNING, 85.0),
        ("memory_utilization", 95.0, DetectionSeverity.CRITICAL, 95.0),
        ("storage_health", 20.0, DetectionSeverity.WARNING, 20.0),
        ("storage_health", 10.1, DetectionSeverity.WARNING, 20.0),
        ("storage_health", 10.0, DetectionSeverity.CRITICAL, 10.0),
    ],
)
def test_threshold_boundaries(
    metric, value, expected_severity, expected_threshold
):
    findings = AnomalyDetector().detect(event(metric, value))

    assert len(findings) == 1
    assert findings[0].severity is expected_severity
    assert findings[0].threshold_value == expected_threshold


@pytest.mark.parametrize(
    ("metric", "value"),
    [
        ("cpu_utilization", 79.9),
        ("memory_utilization", 84.9),
        ("storage_health", 20.1),
        ("storage_health", 100.0),
    ],
)
def test_values_inside_healthy_range_produce_no_finding(metric, value):
    assert AnomalyDetector().detect(event(metric, value)) == ()


def test_cpu_finding_contains_structured_context():
    finding = AnomalyDetector().detect(event("cpu_utilization", 97.5))[0]

    assert finding.rule_id == AnomalyDetector.CPU_RULE_ID
    assert finding.device_id == "DEVICE-001"
    assert finding.metric_name == "cpu_utilization"
    assert finding.observed_value == 97.5
    assert finding.threshold_value == 95.0
    assert finding.unit == "%"
    assert "critical" in finding.message.lower()


def test_unknown_metric_is_ignored():
    assert AnomalyDetector().detect(event("cpu_temperature", 72.0, "Celsius")) == ()


def test_recognized_metric_with_wrong_unit_raises():
    with pytest.raises(MetricUnitError, match="requires unit"):
        AnomalyDetector().detect(event("cpu_utilization", 90.0, "Celsius"))


@pytest.mark.parametrize("value", [-0.1, 100.1])
def test_recognized_percentage_metric_out_of_range_raises(value):
    with pytest.raises(ValueError, match="between 0 and 100"):
        AnomalyDetector().detect(event("cpu_utilization", value))


def test_custom_threshold_configuration_is_used():
    detector = AnomalyDetector(
        DetectionConfig(cpu_warning_percent=70, cpu_critical_percent=90)
    )

    finding = detector.detect(event("cpu_utilization", 72.0))[0]

    assert finding.severity is DetectionSeverity.WARNING
    assert finding.threshold_value == 70


@pytest.mark.parametrize(
    "overrides",
    [
        {"cpu_warning_percent": -1},
        {"memory_critical_percent": 101},
        {"cpu_warning_percent": 95, "cpu_critical_percent": 90},
        {"storage_critical_percent": 20, "storage_warning_percent": 10},
    ],
)
def test_invalid_threshold_configuration_is_rejected(overrides):
    with pytest.raises(ValueError):
        DetectionConfig(**overrides)


def test_detect_many_preserves_input_order():
    detector = AnomalyDetector()
    findings = detector.detect_many(
        [
            event("cpu_utilization", 99),
            event("memory_utilization", 97),
            event("storage_health", 5),
        ]
    )

    assert [finding.rule_id for finding in findings] == [
        AnomalyDetector.CPU_RULE_ID,
        AnomalyDetector.MEMORY_RULE_ID,
        AnomalyDetector.STORAGE_RULE_ID,
    ]
