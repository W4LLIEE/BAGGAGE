from dataclasses import dataclass


@dataclass
class Node:
    node_id: str
    name: str
    kind: str
    processing_time: int = 0
    position: tuple[int, int] = (0, 0)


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


