
from datetime import datetime, timezone
from enum import Enum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class DeviceType(str, Enum):
    CPU = "CPU"
    GPU = "GPU"
    NPU = "NPU"
    STORAGE = "STORAGE"


class Vendor(str, Enum):
    NVIDIA = "NVIDIA"
    AMD = "AMD"
    INTEL = "INTEL"
    QUALCOMM = "QUALCOMM"
    APPLE = "APPLE"
    OTHER = "OTHER"


class TelemetryEvent(BaseModel):
    """A validated hardware telemetry measurement."""

    model_config = ConfigDict(
        extra="forbid",
        frozen=True,
        str_strip_whitespace=True,
        allow_inf_nan=False,
    )

    device_id: str = Field(min_length=1, max_length=128)
    device_type: DeviceType
    vendor: Vendor

    metric_name: str = Field(min_length=1, max_length=64)
    metric_value: float
    unit: str = Field(min_length=1, max_length=32)

    timestamp: datetime

    @field_validator("timestamp")
    @classmethod
    def validate_and_normalize_timestamp(
        cls,
        value: datetime,
    ) -> datetime:
        """Reject naive timestamps and normalize aware timestamps to UTC."""

        if value.tzinfo is None or value.utcoffset() is None:
            raise ValueError("timestamp must include timezone information")

        return value.astimezone(timezone.utc)
