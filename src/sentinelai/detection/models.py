from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from sentinelai.models.telemetry import TelemetryEvent


class DetectionSeverity(str, Enum):
    WARNING = "warning"
    CRITICAL = "critical"


class MetricUnitError(ValueError):
    """Raised when a recognized diagnostic metric uses an unsupported unit."""


@dataclass(frozen=True, slots=True)
class DetectionConfig:
    """Thresholds for the initial deterministic diagnostic rules.

    CPU and memory thresholds trigger when utilization is greater than or
    equal to the configured value. Storage health triggers when health is
    less than or equal to the configured value.
    """

    cpu_warning_percent: float = 80.0
    cpu_critical_percent: float = 95.0
    memory_warning_percent: float = 85.0
    memory_critical_percent: float = 95.0
    storage_warning_percent: float = 20.0
    storage_critical_percent: float = 10.0

    def __post_init__(self) -> None:
        values = (
            self.cpu_warning_percent,
            self.cpu_critical_percent,
            self.memory_warning_percent,
            self.memory_critical_percent,
            self.storage_warning_percent,
            self.storage_critical_percent,
        )
        if any(not 0.0 <= value <= 100.0 for value in values):
            raise ValueError("All detection thresholds must be between 0 and 100.")

        if self.cpu_warning_percent >= self.cpu_critical_percent:
            raise ValueError("CPU warning threshold must be below critical threshold.")
        if self.memory_warning_percent >= self.memory_critical_percent:
            raise ValueError("Memory warning threshold must be below critical threshold.")
        if self.storage_critical_percent >= self.storage_warning_percent:
            raise ValueError(
                "Storage critical threshold must be below warning threshold."
            )


@dataclass(frozen=True, slots=True)
class DiagnosticFinding:
    """A deterministic, structured result produced by a detection rule."""

    rule_id: str
    severity: DetectionSeverity
    device_id: str
    metric_name: str
    observed_value: float
    threshold_value: float
    unit: str
    message: str
    timestamp: datetime

    @classmethod
    def from_event(
        cls,
        event: TelemetryEvent,
        *,
        rule_id: str,
        severity: DetectionSeverity,
        threshold_value: float,
        message: str,
    ) -> "DiagnosticFinding":
        return cls(
            rule_id=rule_id,
            severity=severity,
            device_id=event.device_id,
            metric_name=event.metric_name,
            observed_value=event.metric_value,
            threshold_value=threshold_value,
            unit=event.unit,
            message=message,
            timestamp=event.timestamp,
        )
