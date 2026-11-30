
from core.airport import create_airport
from core.routing import dijkstra

airport = create_airport()

path, distance = dijkstra(
    airport,
    "IND-A",
    "MAKE-01"
)

print("Shortest path:", " -> ".join(path))
print("Total travel time:", distance)

print("\nTesting conveyor failure...")

airport.set_conveyor_status("IND-A", "SCR-01", False)

path, distance = dijkstra(
    airport,
    "IND-A",
    "MAKE-01"
)

print("New shortest path:", " -> ".join(path) if path else "No route")
print("New travel time:", distance)
