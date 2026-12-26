"""
Sensor Node Simulator.
Generates synthetic environmental telemetry frames matching the binary protocol spec.
Used for end-to-end simulation pipelines without physical hardware.
"""

import math
import struct
import time
from typing import Generator

# Protocol constants matching protocol_spec.md
SOF = b"\xAA\x55"
EOF = b"\x0A"
STATUS_READY = 1 << 0
STATUS_ERROR = 1 << 1


def compute_crc16(data: bytes) -> int:
    """CRC-16/CCITT-FALSE (poly=0x1021, init=0xFFFF)."""
    crc = 0xFFFF
    for byte in data:
        crc ^= (byte << 8) & 0xFFFF
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return crc


class SensorNodeSimulator:
    """Simulates a sensor node generating periodic 20-byte binary frames."""

    def __init__(self, node_id: int = 1):
        self.node_id = node_id
        self.seq_num = 0
        self.start_time = time.time()

    def generate_sample(self, inject_error: bool = False) -> bytes:
        """
        Generates one complete 20-byte telemetry frame.
        Simulates diurnal temperature wave, humidity, and atmospheric pressure.
        """
        self.seq_num = (self.seq_num + 1) & 0xFFFF
        elapsed = time.time() - self.start_time
        timestamp_ms = int(elapsed * 1000)

        if inject_error:
            # Faulty sensor reading
            raw_temp = 0
            raw_hum = 0
            raw_press = 0
            status = STATUS_ERROR
        else:
            # Realistic synthetic variations
            temp_val = 22.0 + 5.0 * math.sin(elapsed / 10.0)
            hum_val = 50.0 - 10.0 * math.sin(elapsed / 10.0)
            press_val = 1013.25 + 2.0 * math.cos(elapsed / 20.0)

            raw_temp = int(temp_val * 100)
            raw_hum = int(hum_val * 100)
            raw_press = int(press_val * 10)
            status = STATUS_READY

        payload = struct.pack(
            "<BHihhhBB",
            0x01,          # msg_id: periodic telemetry
            self.seq_num,
            timestamp_ms,
            raw_temp,
            raw_hum,
            raw_press,
            status,
            0x00           # reserved
        )

        crc = compute_crc16(payload)
        return SOF + payload + struct.pack("<H", crc) + EOF


def run_stream(count: int = 10, interval_s: float = 0.1) -> Generator[bytes, None, None]:
    """Yields a stream of telemetry frames for integration testing."""
    sim = SensorNodeSimulator()
    for _ in range(count):
        yield sim.generate_sample()
        time.sleep(interval_s)
