"""
UART byte-stream decoder for fixed-size telemetry frames.

This module extracts candidate frames from arbitrarily sized byte chunks.
CRC and payload validation remain the responsibility of telemetry_parser.
"""

from .telemetry_parser import EOF, FRAME_SIZE, SOF


class TelemetryStreamDecoder:
    """Extract fixed-size frames from a continuous UART byte stream."""

    def __init__(self) -> None:
        self._buffer = bytearray()

    def feed(self, data: bytes) -> list[bytes]:
        """
        Add a chunk of bytes and return any complete candidate frames found.

        The input may contain a partial frame, multiple frames, or leading noise.
        Candidate frames are checked for framing markers here; the telemetry
        parser performs CRC and payload validation.
        """
        if not isinstance(data, (bytes, bytearray)):
            raise TypeError("data must be bytes or bytearray")

        self._buffer.extend(data)
        frames: list[bytes] = []

        while True:
            start = self._buffer.find(SOF)

            if start == -1:
                # Keep a trailing first SOF byte in case the second byte
                # arrives in the next chunk.
                if self._buffer and self._buffer[-1] == SOF[0]:
                    self._buffer[:] = self._buffer[-1:]
                else:
                    self._buffer.clear()
                break

            if start > 0:
                del self._buffer[:start]

            if len(self._buffer) < FRAME_SIZE:
                break

            candidate = bytes(self._buffer[:FRAME_SIZE])

            if candidate[-len(EOF):] == EOF:
                frames.append(candidate)
                del self._buffer[:FRAME_SIZE]
            else:
                # Shift by one byte and search again to recover alignment.
                del self._buffer[0]

        return frames
