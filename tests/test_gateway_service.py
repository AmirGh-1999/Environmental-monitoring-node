import unittest
from gateway.service import GatewayService
from simulators.sensor_node_sim import run_stream, generate_simulated_frame

class TestGatewayService(unittest.TestCase):
    def test_gateway_service_stream_processing(self):
        service = GatewayService()
        # Feed 5 simulated frames through the service stream pipeline
        service.run_stream(run_stream(count=5, interval_s=0.001))
        
        # Verify that all 5 frames were processed without errors
        self.assertEqual(service.processed_count, 5)
        self.assertEqual(service.error_count, 0)

    def test_gateway_service_process_chunk_direct(self):
        service = GatewayService()
        # Generate one valid frame and feed directly to process_chunk
        frame = generate_simulated_frame(seq=1, temp_c=25.0, humidity_rh=50.0, pressure_hpa=1013.25)
        results = service.process_chunk(frame)
        
        self.assertEqual(len(results), 1)
        self.assertEqual(service.processed_count, 1)
        self.assertEqual(service.error_count, 0)
        self.assertEqual(results[0]["sequence_num"], 1)

if __name__ == "__main__":
    unittest.main()
