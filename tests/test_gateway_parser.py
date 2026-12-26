import unittest
import struct
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from gateway.telemetry_parser import (
    parse_telemetry_frame,
    compute_crc16,
    SOF,
    EOF,
    STATUS_READY,
    STATUS_ERROR,
)


class TestGatewayParser(unittest.TestCase):

    def _build_test_frame(self, temp_raw=2534, hum_raw=4520, press_raw=10132, status=STATUS_READY):
        payload = struct.pack(
            "<BHihhhBB",
            0x01,        # msg_id
            42,          # sequence_num
            15000,       # timestamp_ms
            temp_raw,    # temperature (25.34 C)
            hum_raw,     # humidity (45.20 %RH)
            press_raw,   # pressure (1013.2 hPa)
            status,      # sensor_status
            0x00         # reserved
        )
        crc = compute_crc16(payload)
        return SOF + payload + struct.pack("<H", crc) + EOF

    def test_valid_frame_decoding(self):
        frame = self._build_test_frame()
        result = parse_telemetry_frame(frame)

        self.assertTrue(result["valid"])
        self.assertEqual(result["sequence_num"], 42)
        self.assertEqual(result["temperature_c"], 25.34)
        self.assertEqual(result["humidity_rh"], 45.20)
        self.assertEqual(result["pressure_hpa"], 1013.2)
        self.assertFalse(result["sensor_error"])

    def test_crc_error_rejection(self):
        frame = bytearray(self._build_test_frame())
        frame[5] ^= 0xFF  # Corrupt a payload byte
        with self.assertRaises(ValueError) as ctx:
            parse_telemetry_frame(bytes(frame))
        self.assertIn("CRC mismatch", str(ctx.exception))

    def test_sensor_error_flag_handling(self):
        frame = self._build_test_frame(status=STATUS_ERROR)
        result = parse_telemetry_frame(frame)

        self.assertTrue(result["sensor_error"])
        self.assertIsNone(result["temperature_c"])
        self.assertIsNone(result["humidity_rh"])
        self.assertIsNone(result["pressure_hpa"])


if __name__ == "__main__":
    unittest.main()
