from core.graph import AirportGraph, Node

airport = AirportGraph()

airport.add_node(Node("CI-01", "Check-in 1", "checkin"))
airport.add_node(Node("IND-A", "Induction A", "induction"))

airport.add_conveyor("CI-01", "IND-A", 2, 8)

print(airport.adjacency)