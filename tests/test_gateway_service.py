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

    def test_gateway_service_single_chunk(self):
        service = GatewayService()
        # Take exactly 1 chunk directly from the simulation generator
        single_frame_chunk = next(run_stream(count=1, interval_s=0.001))
        results = service.process_chunk(single_frame_chunk)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(service.processed_count, 1)
        self.assertEqual(service.error_count, 0)

if __name__ == "__main__":
    unittest.main()
