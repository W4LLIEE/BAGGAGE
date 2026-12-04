from dataclasses import dataclass


@dataclass
class Node:
    node_id: str
    name: str
    kind: str
    processing_time: int = 0
    position: tuple[int, int] = (0, 0)
    available: bool = True
    queue_capacity: int = 100

@dataclass
class Conveyor:
    destination: str
    travel_time: int
    capacity: int
    available: bool = True

class AirportGraph:
    def __init__(self):
        self.nodes: dict[str, Node] = {}
        self.adjacency: dict[str, list[Conveyor]] = {} 

    def add_node(self, node: Node):
        if node.node_id in self.nodes:
            raise ValueError(f"Node already exists: {node.node_id}")

        self.nodes[node.node_id] = node
        self.adjacency[node.node_id] = []

    def add_conveyor(
    self,
    source: str,
    destination: str,
    travel_time: int,
    capacity: int
    ):
        if source not in self.nodes:
            raise ValueError(f"Unknown source node: {source}")

        if destination not in self.nodes:
            raise ValueError(f"Unknown destination node: {destination}")

        if travel_time <= 0 or capacity <= 0:
            raise ValueError("Travel time and capacity must be positive.")

        conveyor = Conveyor(
            destination=destination,
            travel_time=travel_time,
            capacity=capacity
        )

        self.adjacency[source].append(conveyor)


    def get_neighbors(self, node_id: str):
        if node_id not in self.nodes:
            raise ValueError(f"Unknown node: {node_id}")

        return self.adjacency[node_id]

    def get_conveyor(self, source: str, destination: str):
        for conveyor in self.get_neighbors(source):
            if conveyor.destination == destination:
                return conveyor

        return None

    def set_conveyor_status(
    self,
    source: str,
    destination: str,
    available: bool
    ):
        conveyor = self.get_conveyor(source, destination)

        if conveyor is None:
            raise ValueError(
                f"No conveyor exists from {source} to {destination}"
            )

        conveyor.available = available

    def set_node_status(self, node_id: str, available: bool):
        if node_id not in self.nodes:
            raise ValueError(f"Unknown node: {node_id}")

        self.nodes[node_id].available = available
        
    def node_count(self):
        return len(self.nodes)

    def conveyor_count(self):
        return sum(len(edges) for edges in self.adjacency.values())

    def display(self):
        print("\n========== AIRPORT NETWORK ==========")

        for node_id, node in self.nodes.items():
            print(f"\n{node.name} [{node_id}] ({node.kind})")

            for edge in self.adjacency[node_id]:
                status = "ONLINE" if edge.available else "OFFLINE"

                print(
                    f"  -> {edge.destination} | "
                    f"{edge.travel_time} time units | "
                    f"Capacity: {edge.capacity} | {status}"
                )

        print("\n=====================================")
        print(f"Stations: {self.node_count()}")
        print(f"Conveyors: {self.conveyor_count()}")