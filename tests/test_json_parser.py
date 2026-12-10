
import json

import pytest

from sentinelai.ingestion.json_parser import (
    TelemetryFileError,
    parse_telemetry_file,
)


def valid_record() -> dict:
    """Return a valid synthetic CPU telemetry record."""

    return {
        "device_id": "CPU-001",
        "device_type": "CPU",
        "vendor": "INTEL",
        "metric_name": "temperature",
        "metric_value": 65.5,
        "unit": "Celsius",
        "timestamp": "2026-12-09T12:00:00Z",
    }


def write_json(tmp_path, content: str):
    """Write JSON content to a temporary file."""

    file_path = tmp_path / "telemetry.json"
    file_path.write_text(content, encoding="utf-8")
    return file_path


def test_parse_valid_telemetry_file(tmp_path):
    file_path = write_json(
        tmp_path,
        json.dumps([valid_record()]),
    )

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 1
    assert result.rejected_count == 0
    assert result.accepted_events[0].device_id == "CPU-001"


def test_reject_invalid_record_and_continue(tmp_path):
    invalid_record = valid_record()
    invalid_record["vendor"] = "UNKNOWN_VENDOR"

    records = [
        valid_record(),
        invalid_record,
        valid_record(),
    ]

    file_path = write_json(tmp_path, json.dumps(records))

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 2
    assert result.rejected_count == 1
    assert result.rejected_records[0].record_number == 2


def test_reject_non_object_record(tmp_path):
    records = [
        valid_record(),
        "invalid-record",
    ]

    file_path = write_json(tmp_path, json.dumps(records))

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 1
    assert result.rejected_count == 1
    assert "JSON object" in result.rejected_records[0].errors[0]


def test_reject_null_record(tmp_path):
    records = [
        None,
        valid_record(),
    ]

    file_path = write_json(tmp_path, json.dumps(records))

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 1
    assert result.rejected_count == 1
    assert result.rejected_records[0].record_number == 1


def test_reject_number_record(tmp_path):
    records = [
        42,
        valid_record(),
    ]

    file_path = write_json(tmp_path, json.dumps(records))

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 1
    assert result.rejected_count == 1
    assert result.rejected_records[0].record_number == 1
    assert "JSON object" in result.rejected_records[0].errors[0]


def test_reject_multiple_invalid_records(tmp_path):
    first_invalid = valid_record()
    first_invalid["vendor"] = "INVALID_VENDOR"

    third_invalid = valid_record()
    third_invalid["device_id"] = ""

    records = [
        first_invalid,
        valid_record(),
        third_invalid,
    ]

    file_path = write_json(tmp_path, json.dumps(records))

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 1
    assert result.rejected_count == 2

    rejected_numbers = [
        record.record_number
        for record in result.rejected_records
    ]

    assert rejected_numbers == [1, 3]


def test_reject_malformed_json(tmp_path):
    file_path = write_json(
        tmp_path,
        '{"device_id": "CPU-001"',
    )

    with pytest.raises(TelemetryFileError, match="Invalid JSON"):
        parse_telemetry_file(file_path)


def test_reject_non_array_json(tmp_path):
    file_path = write_json(
        tmp_path,
        json.dumps(valid_record()),
    )

    with pytest.raises(TelemetryFileError, match="top-level array"):
        parse_telemetry_file(file_path)


def test_missing_file_raises_error(tmp_path):
    file_path = tmp_path / "missing.json"

    with pytest.raises(TelemetryFileError, match="Unable to read"):
        parse_telemetry_file(file_path)


def test_empty_array_returns_empty_result(tmp_path):
    file_path = write_json(tmp_path, "[]")

    result = parse_telemetry_file(file_path)

    assert result.accepted_count == 0
    assert result.rejected_count == 0
