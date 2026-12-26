import unittest
import struct
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from gateway.stream_decoder import TelemetryStreamDecoder
from gateway.telemetry_parser import compute_crc16, SOF, EOF, STATUS_READY


class TestStreamDecoder(unittest.TestCase):

    def _build_valid_frame(self, seq=1):
        payload = struct.pack(
            "<BHihhhBB",
            0x01,        # msg_id
            seq,         # sequence_num
            1000 * seq,  # timestamp_ms
            2500,        # temp (25.00 C)
            5000,        # hum (50.00 %RH)
            10130,       # press (1013.0 hPa)
            STATUS_READY,
            0x00
        )
        crc = compute_crc16(payload)
        return SOF + payload + struct.pack("<H", crc) + EOF

    def setUp(self):
        self.decoder = TelemetryStreamDecoder()

    def test_single_complete_frame(self):
        frame = self._build_valid_frame(1)
        extracted = self.decoder.feed(frame)
        self.assertEqual(len(extracted), 1)
        self.assertEqual(extracted[0], frame)

    def test_fragmented_delivery(self):
        frame = self._build_valid_frame(2)
        # Feed byte by byte
        extracted = []
        for i in range(len(frame)):
            chunk = frame[i:i+1]
            extracted.extend(self.decoder.feed(chunk))

        self.assertEqual(len(extracted), 1)
        self.assertEqual(extracted[0], frame)

    def test_leading_noise_and_recovery(self):
        noise = b"\x00\xFF\xAA\x00\x12\x34"  # Contains false preamble bytes
        frame = self._build_valid_frame(3)
        extracted = self.decoder.feed(noise + frame)

        self.assertEqual(len(extracted), 1)
        self.assertEqual(extracted[0], frame)

    def test_multiple_consecutive_frames(self):
        f1 = self._build_valid_frame(4)
        f2 = self._build_valid_frame(5)
        extracted = self.decoder.feed(f1 + f2)

        self.assertEqual(len(extracted), 2)
        self.assertEqual(extracted[0], f1)
        self.assertEqual(extracted[1], f2)


if __name__ == "__main__":
    unittest.main()
