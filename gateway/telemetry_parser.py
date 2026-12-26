"""
Telemetry Protocol Parser for Linux Gateway.
Parses fixed 20-byte binary telemetry frames received over UART.
"""

import struct
from typing import Dict, Any, Optional

FRAME_SIZE = 20
PAYLOAD_SIZE = 15
SOF = b"\xAA\x55"
EOF = b"\x0A"

STATUS_READY = 1 << 0
STATUS_ERROR = 1 << 1
STATUS_STALE = 1 << 2


def compute_crc16(data: bytes) -> int:
    """Compute CRC-16/CCITT-FALSE (poly=0x1021, init=0xFFFF)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8) & 0xFFFF
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


def parse_telemetry_frame(frame: bytes) -> Dict[str, Any]:
    """
    Validates and decodes a 20-byte telemetry frame.
    
    Returns a dictionary with parsed physical values and metadata,
    or raises ValueError on any framing/checksum/validation error.
    """
    if len(frame) != FRAME_SIZE:
        raise ValueError(f"Invalid frame length: expected {FRAME_SIZE}, got {len(frame)}")

    if frame[0:2] != SOF:
        raise ValueError(f"Invalid SOF preamble: {frame[0:2].hex()}")

    if frame[19:20] != EOF:
        raise ValueError(f"Invalid EOF terminator: {frame[19:20].hex()}")

    payload = frame[2:17]
    received_crc = struct.unpack("<H", frame[17:19])[0]
    expected_crc = compute_crc16(payload)

    if received_crc != expected_crc:
        raise ValueError(f"CRC mismatch: expected 0x{expected_crc:04X}, got 0x{received_crc:04X}")

    (
        msg_id,
        sequence_num,
        timestamp_ms,
        raw_temp,
        raw_hum,
        raw_press,
        sensor_status,
        reserved,
    ) = struct.unpack("<BHihhhBB", payload)

    is_error = bool(sensor_status & STATUS_ERROR)

    return {
        "valid": True,
        "msg_id": msg_id,
        "sequence_num": sequence_num,
        "timestamp_ms": timestamp_ms,
        "sensor_status_raw": sensor_status,
        "sensor_error": is_error,
        # Scaled engineering units (only valid if sensor is not in error)
        "temperature_c": None if is_error else round(raw_temp * 0.01, 2),
        "humidity_rh": None if is_error else round(raw_hum * 0.01, 2),
        "pressure_hpa": None if is_error else round(raw_press * 0.1, 1),
    }
