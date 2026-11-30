from core.graph import AirportGraph, Node

airport = AirportGraph()

airport.add_node(Node("CI-01", "Check-in 1", "checkin"))
airport.add_node(Node("IND-A", "Induction A", "induction"))
airport.add_node(Node("SCR-01", "Scanner 1", "scanner"))
airport.add_node(Node("CI-02", "Check-in 1", "scanner"))
airport.add_node(Node("SCR-02", "Scanner 2", "scanner"))


airport.add_conveyor("CI-01", "IND-A", 2, 8)
airport.add_conveyor("IND-A", "SCR-01", 3, 10)

airport.set_conveyor_status("IND-A", "SCR-01", False)


airport.display()