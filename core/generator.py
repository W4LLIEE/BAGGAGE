import random

from core.baggage import Baggage


def generate_bags(count, airport, seed=None):
    rng = random if seed is None else random.Random(seed)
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
            flight_id=f"FL-{rng.randint(100, 999)}",
            destination=rng.choice(loading_nodes),
            priority=rng.choices(
                [1, 2, 3],
                weights=[15, 70, 15]
            )[0]
        )

        start_node = rng.choice(checkin_nodes)
        bags.append((bag, start_node))

    return bags
