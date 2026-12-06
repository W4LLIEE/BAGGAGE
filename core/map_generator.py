import random

from core.graph import AirportGraph, Node


def generate_random_airport(seed=None):
    rng = random.Random(seed)
    airport = AirportGraph()

    # Each layer represents one stage of baggage processing.
    layers = [
        ("CI", "checkin", rng.randint(3, 5)),
        ("IND", "induction", rng.randint(2, 3)),
        ("SCR", "scanner", rng.randint(2, 4)),
        ("JCT", "junction", rng.randint(2, 4)),
        ("SORT", "sorter", rng.randint(2, 3)),
        ("JCT-F", "junction", rng.randint(2, 4)),
        ("LOAD", "loading", rng.randint(3, 5)),
    ]

    layer_nodes = []

    # Create nodes and arrange them visually in layers.
    for layer_index, (prefix, kind, count) in enumerate(layers):
        current_layer = []

        for i in range(count):
            node_id = f"{prefix}-{i + 1:02d}"

            node = Node(
                node_id=node_id,
                name=f"{kind.title()} {i + 1}",
                kind=kind,
                processing_time=rng.randint(1, 4),
                position=(layer_index * 3, i * 2),
                queue_capacity=rng.randint(8, 15),
            )

            airport.add_node(node)
            current_layer.append(node_id)

        layer_nodes.append(current_layer)

    # Connect two consecutive layers while guaranteeing
    # every node has an incoming and outgoing connection.
    def connect_layers(sources, destinations):
        connections = set()

        # Every source connects to at least one destination.
        for source in sources:
            destination = rng.choice(destinations)
            connections.add((source, destination))

        # Every destination receives at least one connection.
        for destination in destinations:
            source = rng.choice(sources)
            connections.add((source, destination))

        # Add some extra connections for route variety.
        for source in sources:
            for destination in destinations:
                if rng.random() < 0.3:
                    connections.add((source, destination))

        for source, destination in connections:
            airport.add_conveyor(
                source,
                destination,
                travel_time=rng.randint(1, 5),
                capacity=rng.randint(5, 12),
            )

    for i in range(len(layer_nodes) - 1):
        connect_layers(layer_nodes[i], layer_nodes[i + 1])

    validate_airport(airport)

    return airport


def validate_airport(airport):
    """Ensure the generated airport has valid baggage routes."""

    checkins = [
        node_id
        for node_id, node in airport.nodes.items()
        if node.kind == "checkin"
    ]

    loading_stations = {
        node_id
        for node_id, node in airport.nodes.items()
        if node.kind == "loading"
    }

    if not checkins or not loading_stations:
        raise ValueError("Airport must have check-in and loading stations.")

    # Check that every check-in can reach at least one loading station.
    for start in checkins:
        visited = set()
        stack = [start]
        found_loading = False

        while stack:
            current = stack.pop()

            if current in visited:
                continue

            visited.add(current)

            if current in loading_stations:
                found_loading = True
                break

            for conveyor in airport.get_neighbors(current):
                if conveyor.available:
                    stack.append(conveyor.destination)

        if not found_loading:
            raise ValueError(
                f"No loading station reachable from {start}"
            )

    return True
