
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from sentinelai.models.telemetry import TelemetryEvent


class TelemetryFileError(Exception):
    """Raised when a telemetry JSON file cannot be read or parsed."""


@dataclass(frozen=True)
class RejectedTelemetryRecord:
    """Information about an individual rejected telemetry record."""

    record_number: int
    errors: tuple[str, ...]


@dataclass(frozen=True)
class TelemetryIngestionResult:
    """Contains successfully validated and rejected telemetry records."""

    accepted_events: tuple[TelemetryEvent, ...]
    rejected_records: tuple[RejectedTelemetryRecord, ...]

    @property
    def accepted_count(self) -> int:
        return len(self.accepted_events)

    @property
    def rejected_count(self) -> int:
        return len(self.rejected_records)


def parse_telemetry_file(
    file_path: str | Path,
) -> TelemetryIngestionResult:
    """
    Read a JSON array and validate its records.

    Invalid individual records are rejected without stopping
    the processing of subsequent records.
    """

    path = Path(file_path)

    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise TelemetryFileError(
            f"Unable to read telemetry file: {path}"
        ) from exc

    try:
        raw_records: Any = json.loads(content)
    except json.JSONDecodeError as exc:
        raise TelemetryFileError(
            f"Invalid JSON at line {exc.lineno}, "
            f"column {exc.colno}: {exc.msg}"
        ) from exc

    if not isinstance(raw_records, list):
        raise TelemetryFileError(
            "Telemetry JSON must contain a top-level array."
        )

    accepted_events: list[TelemetryEvent] = []
    rejected_records: list[RejectedTelemetryRecord] = []

    for record_number, raw_record in enumerate(raw_records, start=1):

        if not isinstance(raw_record, dict):
            rejected_records.append(
                RejectedTelemetryRecord(
                    record_number=record_number,
                    errors=("Each telemetry record must be a JSON object.",),
                )
            )
            continue

        try:
            event = TelemetryEvent.model_validate(raw_record)
            accepted_events.append(event)

        except ValidationError as exc:
            error_messages = tuple(
                f"{'.'.join(str(part) for part in error['loc'])}: "
                f"{error['msg']}"
                for error in exc.errors()
            )

            rejected_records.append(
                RejectedTelemetryRecord(
                    record_number=record_number,
                    errors=error_messages,
                )
            )

    return TelemetryIngestionResult(
        accepted_events=tuple(accepted_events),
        rejected_records=tuple(rejected_records),
    )
    
  

