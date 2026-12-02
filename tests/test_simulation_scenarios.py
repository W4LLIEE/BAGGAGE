import unittest

from core.airport import create_airport
from core.baggage import Baggage, BaggageStatus
from core.generator import generate_bags
from core.simulation import BaggageSimulation


class SimulationScenarioTests(unittest.TestCase):

    def test_deterministic_generation(self):
        airport = create_airport()

        first = generate_bags(20, airport, seed=42)
        second = generate_bags(20, airport, seed=42)

        first_data = [
            (b.bag_id, b.flight_id, b.destination, b.priority, start)
            for b, start in first
        ]

        second_data = [
            (b.bag_id, b.flight_id, b.destination, b.priority, start)
            for b, start in second
        ]

        self.assertEqual(first_data, second_data)

    def test_mid_simulation_rerouting(self):
        airport = create_airport()
        simulation = BaggageSimulation(airport)

        bag = Baggage(
            bag_id="TEST-001",
            flight_id="FL-001",
            destination="MAKE-01",
            priority=1
        )

        simulation.add_bag(bag, "CI-01")

        # Wait until the bag is processing at IND-A.
        for _ in range(100):
            if (
                bag.current_node == "IND-A"
                and bag.status == BaggageStatus.PROCESSING
            ):
                break
            simulation.step()

        self.assertEqual(bag.current_node, "IND-A")
        self.assertEqual(bag.status, BaggageStatus.PROCESSING)

        airport.get_conveyor("IND-A", "SCR-01").available = False

        simulation.run()

        self.assertEqual(bag.status, BaggageStatus.DELIVERED)
        self.assertGreaterEqual(bag.reroute_count, 1)
        self.assertEqual(simulation.check_duplicates(), {})
        self.assertEqual(simulation.check_orphans(), [])

    def test_conveyor_congestion(self):
        airport = create_airport()
        airport.get_conveyor("CI-01", "IND-A").capacity = 1

        simulation = BaggageSimulation(airport)

        for i in range(5):
            bag = Baggage(
                bag_id=f"TEST-{i:03}",
                flight_id="FL-001",
                destination="MAKE-01",
                priority=1
            )
            simulation.add_bag(bag, "CI-01")

        stats = simulation.run()

        self.assertEqual(stats["delivered"], 5)
        self.assertGreater(stats["congestion_waits"], 0)
        self.assertEqual(simulation.check_duplicates(), {})
        self.assertEqual(simulation.check_orphans(), [])

    def test_combined_stress_scenario(self):
        airport = create_airport()
        simulation = BaggageSimulation(airport)

        bags = generate_bags(1000, airport, seed=42)

        for bag, start_node in bags:
            simulation.add_bag(bag, start_node)

        # Reduce all conveyor capacities.
        for edges in airport.adjacency.values():
            for conveyor in edges:
                conveyor.capacity = 2

        # Introduce a mid-simulation failure.
        for _ in range(300):
            simulation.step()

        airport.get_conveyor("IND-A", "SCR-01").available = False

        stats = simulation.run()

        self.assertEqual(stats["delivered"], 1000)
        self.assertEqual(stats["lost"], 0)
        self.assertEqual(stats["incomplete"], 0)
        self.assertGreater(stats["reroutes"], 0)
        self.assertGreater(stats["congestion_waits"], 0)
        self.assertEqual(stats["unaccounted_time"], 0)
        self.assertEqual(simulation.check_duplicates(), {})
        self.assertEqual(simulation.check_orphans(), [])


if __name__ == "__main__":
    unittest.main()