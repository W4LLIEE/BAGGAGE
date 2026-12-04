
from core.min_heap import MinHeap


def dijkstra(airport, start, destination):
    if start not in airport.nodes:
        raise ValueError(f"Unknown start node: {start}")

    if destination not in airport.nodes:
        raise ValueError(f"Unknown destination node: {destination}")

    if not airport.nodes[start].available:
        return None, float("inf")

    if not airport.nodes[destination].available:
        return None, float("inf")

    distances = {node: float("inf") for node in airport.nodes}
    previous = {node: None for node in airport.nodes}

    distances[start] = 0

    priority_queue = MinHeap()
    priority_queue.push((0, start))

    while not priority_queue.is_empty():
        current_distance, current_node = priority_queue.pop()

        if current_distance > distances[current_node]:
            continue

        if current_node == destination:
            break

        for conveyor in airport.get_neighbors(current_node):
            if not conveyor.available:
                continue

            neighbor = conveyor.destination

            if not airport.nodes[neighbor].available:
                continue

            new_distance = (
                current_distance
                + conveyor.travel_time
                + airport.nodes[neighbor].processing_time
            )

            if new_distance < distances[neighbor]:
                distances[neighbor] = new_distance
                previous[neighbor] = current_node

                priority_queue.push((new_distance, neighbor))

    if distances[destination] == float("inf"):
        return None, float("inf")

    path = []
    current = destination

    while current is not None:
        path.append(current)
        current = previous[current]

    path.reverse()

    return path, distances[destination]
