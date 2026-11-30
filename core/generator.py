import random

from core.baggage import Baggage


def generate_bags(count, airport):
    bags = []

    checkin_nodes = [
        node_id
        for node_id, node in airport.nodes.items()
        if node.kind == "checkin"
    ]

    loading_nodes = [
        node_id
        for node_id, node in airport.nodes.items()
        if node.kind == "loading"
    ]

    for i in range(1, count + 1):
        bag = Baggage(
            bag_id=f"BAG-{i:05}",
            flight_id=f"FL-{random.randint(100, 999)}",
            destination=random.choice(loading_nodes),
            priority=random.choices(
                [1, 2, 3],
                weights=[15, 70, 15]
            )[0]
        )

        start_node = random.choice(checkin_nodes)
        bags.append((bag, start_node))

    return bags
