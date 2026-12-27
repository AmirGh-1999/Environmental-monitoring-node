import unittest
import io
import contextlib
from gateway.service import run_service

class TestGatewayService(unittest.TestCase):
    def test_run_service_stream_processing(self):
        # Capture standard output during simulated service execution
        stdout_capture = io.StringIO()
        with contextlib.redirect_stdout(stdout_capture):
            run_service(frames_to_run=5, sample_interval_sec=0.001)

        output = stdout_capture.getvalue()
        # Verify that the service processed and printed log entries
        self.assertIn("Starting Gateway Telemetry Ingestion Service", output)
        self.assertIn("Parsed Telemetry Packet", output)
        self.assertIn("Status=OK", output)

if __name__ == "__main__":
    unittest.main()
