"""
Gateway Service Runner.
Processes continuous telemetry streams, validates framing/CRC,
and dispatches clean engineering data to local logs or storage.
"""

import json
import logging
from typing import Iterable, Optional

from .stream_decoder import TelemetryStreamDecoder
from .telemetry_parser import parse_telemetry_frame

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("GatewayService")


class GatewayService:
    """Consumes byte streams and processes telemetry frames."""

    def __init__(self):
        self.decoder = TelemetryStreamDecoder()
        self.processed_count = 0
        self.error_count = 0

    def process_chunk(self, chunk: bytes) -> list[dict]:
        """Feeds a byte chunk into the decoder and parses any completed frames."""
        frames = self.decoder.feed(chunk)
        results = []

        for frame in frames:
            try:
                parsed = parse_telemetry_frame(frame)
                self.processed_count += 1

                if parsed.get("sensor_error"):
                    logger.warning(
                        f"Sensor fault detected in frame seq={parsed['sequence_num']}"
                    )
                else:
                    logger.info(
                        f"Valid Telemetry: seq={parsed['sequence_num']} | "
                        f"Temp={parsed['temperature_c']}°C | "
                        f"Hum={parsed['humidity_rh']}% | "
                        f"Press={parsed['pressure_hpa']}hPa"
                    )

                results.append(parsed)

            except ValueError as err:
                self.error_count += 1
                logger.error(f"Frame validation failure: {err}")

        return results

    def run_stream(self, stream: Iterable[bytes]) -> None:
        """Processes an iterable stream of raw byte chunks."""
        for chunk in stream:
            self.process_chunk(chunk)


if __name__ == "__main__":
    import sys
    import os
    sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    from simulators.sensor_node_sim import run_stream

    logger.info("Starting Gateway Service in simulation mode (10 samples)...")
    service = GatewayService()
    service.run_stream(run_stream(count=10, interval_s=0.05))
    logger.info(
        f"Execution finished. Total processed: {service.processed_count}, Errors: {service.error_count}"
    )
