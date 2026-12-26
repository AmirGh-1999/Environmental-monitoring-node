"""
End-to-End integration test:
Sensor Node Simulator -> Stream Decoder -> Gateway Parser.
Validates the complete telemetry pipeline without physical hardware.
"""

import unittest
import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from simulators.sensor_node_sim import SensorNodeSimulator
from gateway.stream_decoder import TelemetryStreamDecoder
from gateway.telemetry_parser import parse_telemetry_frame


class TestEndToEndSimulation(unittest.TestCase):

    def setUp(self):
        self.sim = SensorNodeSimulator(node_id=1)
        self.decoder = TelemetryStreamDecoder()

    def test_pipeline_normal_frames(self):
        # Generate 5 successive synthetic samples
        for expected_seq in range(1, 6):
            raw_frame = self.sim.generate_sample(inject_error=False)

            # Stream decoder processes chunks
            frames = self.decoder.feed(raw_frame)
            self.assertEqual(len(frames), 1, "Should extract exactly one frame")

            # Gateway parser extracts engineering units
            data = parse_telemetry_frame(frames[0])
            self.assertTrue(data["valid"])
            self.assertEqual(data["sequence_num"], expected_seq)
            self.assertFalse(data["sensor_error"])

            # Verify reasonable physical bounds (diurnal model)
            self.assertTrue(15.0 <= data["temperature_c"] <= 30.0)
            self.assertTrue(35.0 <= data["humidity_rh"] <= 65.0)
            self.assertTrue(1010.0 <= data["pressure_hpa"] <= 1016.0)

    def test_pipeline_sensor_fault_injection(self):
        # Generate a fault-injected frame
        fault_frame = self.sim.generate_sample(inject_error=True)
        frames = self.decoder.feed(fault_frame)
        self.assertEqual(len(frames), 1)

        data = parse_telemetry_frame(frames[0])
        self.assertTrue(data["valid"])
        self.assertTrue(data["sensor_error"])
        self.assertIsNone(data["temperature_c"])
        self.assertIsNone(data["humidity_rh"])
        self.assertIsNone(data["pressure_hpa"])


if __name__ == "__main__":
    unittest.main()
