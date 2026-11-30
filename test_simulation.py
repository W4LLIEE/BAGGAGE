from core.airport import create_airport
from core.simulation import BaggageSimulation
from core.generator import generate_bags

airport = create_airport()
simulation = BaggageSimulation(airport)

bags = generate_bags(1000, airport)

for bag, start_node in bags:
    simulation.add_bag(bag, start_node)

statistics = simulation.run()

print("\n========== 1000 BAG SIMULATION ==========")

for key, value in statistics.items():
    print(f"{key}: {value}")

print("=========================================")
