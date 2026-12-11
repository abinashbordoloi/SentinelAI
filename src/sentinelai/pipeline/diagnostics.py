from dataclasses import dataclass
from pathlib import Path

from sentinelai.detection.engine import AnomalyDetector
from sentinelai.detection.models import DiagnosticFinding
from sentinelai.ingestion.json_parser import (
    TelemetryIngestionResult,
    parse_telemetry_file,
)
from sentinelai.models.telemetry import TelemetryEvent


@dataclass(frozen=True, slots=True)
class DetectionError:
    """A record accepted by ingestion but not evaluable by a detection rule."""

    record_number: int
    device_id: str
    metric_name: str
    message: str


@dataclass(frozen=True, slots=True)
class DiagnosticPipelineResult:
    """Combined ingestion and anomaly-detection output."""

    ingestion: TelemetryIngestionResult
    findings: tuple[DiagnosticFinding, ...]
    detection_errors: tuple[DetectionError, ...]

    @property
    def accepted_count(self) -> int:
        return self.ingestion.accepted_count

    @property
    def rejected_count(self) -> int:
        return self.ingestion.rejected_count


def run_diagnostics(
    file_path: str | Path,
    detector: AnomalyDetector | None = None,
) -> DiagnosticPipelineResult:
    """Ingest a telemetry file and evaluate every accepted record.

    A metric-specific detection error is isolated to its record. File-level
    ingestion errors continue to raise TelemetryFileError.
    """
    ingestion = parse_telemetry_file(file_path)
    active_detector = detector or AnomalyDetector()

    findings: list[DiagnosticFinding] = []
    detection_errors: list[DetectionError] = []

    rejected_numbers = {
        rejected.record_number for rejected in ingestion.rejected_records
    }
    accepted_index = 0
    total_records = ingestion.accepted_count + ingestion.rejected_count

    for source_record_number in range(1, total_records + 1):
        if source_record_number in rejected_numbers:
            continue

        event = ingestion.accepted_events[accepted_index]
        accepted_index += 1

        try:
            findings.extend(active_detector.detect(event))
        except ValueError as exc:
            detection_errors.append(
                DetectionError(
                    record_number=source_record_number,
                    device_id=event.device_id,
                    metric_name=event.metric_name,
                    message=str(exc),
                )
            )

    return DiagnosticPipelineResult(
        ingestion=ingestion,
        findings=tuple(findings),
        detection_errors=tuple(detection_errors),
    )
