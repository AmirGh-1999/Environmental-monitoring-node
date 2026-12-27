import unittest
import io
import contextlib
from gateway.service import GatewayService

class TestGatewayService(unittest.TestCase):
    def test_gateway_service_stream_processing(self):
        service = GatewayService()
        stdout_capture = io.StringIO()
        
        with contextlib.redirect_stdout(stdout_capture):
            service.run(frames_to_run=5, sample_interval_sec=0.001)

        output = stdout_capture.getvalue()
        self.assertIn("Starting Gateway Telemetry Ingestion Service", output)
        self.assertIn("Parsed Telemetry Packet", output)
        self.assertIn("Status=OK", output)

if __name__ == "__main__":
    unittest.main()
