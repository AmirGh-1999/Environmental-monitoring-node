import unittest
from gateway.service import GatewayService
from simulators.sensor_node_sim import run_stream

class TestGatewayService(unittest.TestCase):
    def test_gateway_service_stream_processing(self):
        service = GatewayService()
        
        # Feed 5 simulated frames through the service stream pipeline
        service.run_stream(run_stream(count=5, interval_s=0.001))
        
        # Verify that all 5 frames were processed without errors
        self.assertEqual(service.processed_count, 5)
        self.assertEqual(service.error_count, 0)

    def test_gateway_service_chunk_with_corrupted_frame(self):
        service = GatewayService()
        # Feed a frame with broken CRC to check error counting
        corrupted_chunk = bytes([0xAA, 0x55, 0x01, 0x00, 0x00, 0x00, 0x00, 0x00,
                                0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00,
                                0x00, 0xFF, 0xFF, 0x0D])
        service.process_chunk(corrupted_chunk)
        self.assertEqual(service.error_count, 1)

if __name__ == "__main__":
    unittest.main()
