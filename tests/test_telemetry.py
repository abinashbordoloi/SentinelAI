
from datetime import datetime, timezone, timedelta

import pytest
from pydantic import ValidationError

from sentinelai.models.telemetry import (
    DeviceType,
    Vendor,
    TelemetryEvent,
)


def create_valid_event(**overrides):
    """Create a valid telemetry event for testing."""

    data = {
        "device_id": "GPU-001",
        "device_type": DeviceType.GPU,
        "vendor": Vendor.NVIDIA,
        "metric_name": "temperature",
        "metric_value": 67.2,
        "unit": "celsius",
        "timestamp": datetime.now(timezone.utc),
    }

    data.update(overrides)

    return TelemetryEvent(**data)


def test_valid_telemetry_event():
    event = create_valid_event()

    assert event.device_id == "GPU-001"
    assert event.device_type == DeviceType.GPU
    assert event.vendor == Vendor.NVIDIA
    assert event.metric_value == 67.2


def test_reject_nan_measurement():
    with pytest.raises(ValidationError):
        create_valid_event(metric_value=float("nan"))


def test_reject_infinite_measurement():
    with pytest.raises(ValidationError):
        create_valid_event(metric_value=float("inf"))


def test_reject_invalid_vendor():
    with pytest.raises(ValidationError):
        create_valid_event(vendor="NVIDA")


def test_reject_empty_device_id():
    with pytest.raises(ValidationError):
        create_valid_event(device_id="   ")


def test_reject_unknown_field():
    with pytest.raises(ValidationError):
        create_valid_event(unexpected_field="invalid")


def test_reject_timezone_naive_timestamp():
    naive_timestamp = datetime(2026, 12, 5, 15, 30, 0)

    with pytest.raises(ValidationError):
        create_valid_event(timestamp=naive_timestamp)


def test_convert_timestamp_to_utc():
    ist_timestamp = datetime(
        2026, 12, 5, 21, 0, 0,
        tzinfo=timezone(timedelta(hours=5, minutes=30)),
    )

    event = create_valid_event(timestamp=ist_timestamp)

    assert event.timestamp.tzinfo == timezone.utc
    assert event.timestamp.hour == 15
    assert event.timestamp.minute == 30


def test_event_is_immutable():
    event = create_valid_event()

    with pytest.raises(ValidationError):
        event.metric_value = 80.0



def test_reject_negative_infinity():
    with pytest.raises(ValidationError):
        create_valid_event(metric_value=float("-inf"))


def test_strip_whitespace_from_strings():
    event = create_valid_event(
        device_id="  GPU-001  ",
        metric_name="  temperature  ",
        unit="  celsius  ",
    )

    assert event.device_id == "GPU-001"
    assert event.metric_name == "temperature"
    assert event.unit == "celsius"


def test_reject_empty_metric_name():
    with pytest.raises(ValidationError):
        create_valid_event(metric_name="")


def test_accept_negative_temperature():
    event = create_valid_event(
        metric_name="temperature",
        metric_value=-5.5,
        unit="celsius",
    )

    assert event.metric_value == -5.5
