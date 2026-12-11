from collections.abc import Iterable

from sentinelai.detection.models import (
    DetectionConfig,
    DetectionSeverity,
    DiagnosticFinding,
    MetricUnitError,
)
from sentinelai.models.telemetry import TelemetryEvent


class AnomalyDetector:
    """Evaluate telemetry using deterministic, threshold-based rules."""

    CPU_RULE_ID = "CPU-UTILIZATION-001"
    MEMORY_RULE_ID = "MEMORY-UTILIZATION-001"
    STORAGE_RULE_ID = "STORAGE-HEALTH-001"

    _METRIC_RULES = {
        "cpu_utilization": ("cpu", "%"),
        "memory_utilization": ("memory", "%"),
        "storage_health": ("storage", "%"),
    }

    def __init__(self, config: DetectionConfig | None = None) -> None:
        self.config = config or DetectionConfig()

    def detect(self, event: TelemetryEvent) -> tuple[DiagnosticFinding, ...]:
        """Return zero or one finding for a single telemetry event.

        Unrecognized metrics are intentionally ignored. Recognized metrics
        must use percent units; an incompatible unit is reported explicitly.
        """
        metric_name = event.metric_name.casefold()
        rule_definition = self._METRIC_RULES.get(metric_name)

        if rule_definition is None:
            return ()

        metric_kind, expected_unit = rule_definition
        if event.unit != expected_unit:
            raise MetricUnitError(
                f"Metric '{event.metric_name}' requires unit "
                f"'{expected_unit}', received '{event.unit}'."
            )

        value = event.metric_value
        if not 0.0 <= value <= 100.0:
            raise ValueError(
                f"Metric '{event.metric_name}' must be between 0 and 100."
            )

        if metric_kind == "cpu":
            return self._detect_high_utilization(
                event,
                warning=self.config.cpu_warning_percent,
                critical=self.config.cpu_critical_percent,
                rule_id=self.CPU_RULE_ID,
                label="CPU utilization",
            )

        if metric_kind == "memory":
            return self._detect_high_utilization(
                event,
                warning=self.config.memory_warning_percent,
                critical=self.config.memory_critical_percent,
                rule_id=self.MEMORY_RULE_ID,
                label="Memory utilization",
            )

        return self._detect_low_storage_health(event)

    def detect_many(
        self,
        events: Iterable[TelemetryEvent],
    ) -> tuple[DiagnosticFinding, ...]:
        """Detect anomalies while preserving input order and rule output order."""
        findings: list[DiagnosticFinding] = []
        for event in events:
            findings.extend(self.detect(event))
        return tuple(findings)

    @staticmethod
    def _detect_high_utilization(
        event: TelemetryEvent,
        *,
        warning: float,
        critical: float,
        rule_id: str,
        label: str,
    ) -> tuple[DiagnosticFinding, ...]:
        value = event.metric_value

        if value >= critical:
            return (
                DiagnosticFinding.from_event(
                    event,
                    rule_id=rule_id,
                    severity=DetectionSeverity.CRITICAL,
                    threshold_value=critical,
                    message=f"{label} is critical at {value:.1f}% (threshold: {critical:.1f}%).",
                ),
            )

        if value >= warning:
            return (
                DiagnosticFinding.from_event(
                    event,
                    rule_id=rule_id,
                    severity=DetectionSeverity.WARNING,
                    threshold_value=warning,
                    message=f"{label} is elevated at {value:.1f}% (threshold: {warning:.1f}%).",
                ),
            )

        return ()

    def _detect_low_storage_health(
        self,
        event: TelemetryEvent,
    ) -> tuple[DiagnosticFinding, ...]:
        value = event.metric_value
        warning = self.config.storage_warning_percent
        critical = self.config.storage_critical_percent

        if value <= critical:
            return (
                DiagnosticFinding.from_event(
                    event,
                    rule_id=self.STORAGE_RULE_ID,
                    severity=DetectionSeverity.CRITICAL,
                    threshold_value=critical,
                    message=(
                        f"Storage health is critical at {value:.1f}% "
                        f"(threshold: {critical:.1f}%)."
                    ),
                ),
            )

        if value <= warning:
            return (
                DiagnosticFinding.from_event(
                    event,
                    rule_id=self.STORAGE_RULE_ID,
                    severity=DetectionSeverity.WARNING,
                    threshold_value=warning,
                    message=(
                        f"Storage health is degraded at {value:.1f}% "
                        f"(threshold: {warning:.1f}%)."
                    ),
                ),
            )

        return ()
