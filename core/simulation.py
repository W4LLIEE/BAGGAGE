from core.routing import dijkstra
from core.priority_queue import BaggagePriorityQueue
from core.baggage import BaggageStatus


class BaggageSimulation:
    def __init__(self, airport):
        self.airport = airport
        self.time = 0

        self.station_queues = {
            node_id: BaggagePriorityQueue()
            for node_id in airport.nodes
        }

        self.processing = {}
        self.ready_to_depart = {
            node_id: []
            for node_id in airport.nodes
        }

        self.in_transit = []
        self.bags = []

    def add_bag(self, bag, start_node):
        path, distance = dijkstra(
            self.airport,
            start_node,
            bag.destination
        )

        if path is None:
            bag.status = BaggageStatus.LOST
            self.bags.append(bag)
            return

        bag.current_node = start_node
        bag.set_route(path)
        bag.arrival_time = self.time

        self.bags.append(bag)

        if len(path) == 1:
            bag.mark_delivered(self.time)
        else:
            self.ready_to_depart[start_node].append(bag)

    def process_arrivals(self):
        remaining = []

        for arrival_time, bag, node_id in self.in_transit:
            if arrival_time <= self.time:
                bag.move_to(node_id)

                if node_id == bag.destination:
                    bag.mark_delivered(self.time)
                else:
                    bag.status = BaggageStatus.WAITING
                    self.station_queues[node_id].enqueue(bag)
            else:
                remaining.append((arrival_time, bag, node_id))

        self.in_transit = remaining

    def finish_processing(self):
        for node_id, (finish_time, bag) in list(
            self.processing.items()
        ):
            if finish_time <= self.time:
                self.ready_to_depart[node_id].append(bag)
                del self.processing[node_id]

    def dispatch_bags(self):
        used_capacity = {}

        for node_id, bags in self.ready_to_depart.items():
            remaining = []

            for bag in bags:
                next_node = bag.next_node()

                if next_node is None:
                    bag.mark_delivered(self.time)
                    continue

                conveyor = self.airport.get_conveyor(
                    node_id,
                    next_node
                )

                if conveyor is None or not conveyor.available:
                    path, _ = dijkstra(
                        self.airport,
                        node_id,
                        bag.destination
                    )

                    if path is None:
                        bag.status = BaggageStatus.LOST
                        continue

                    bag.set_route(path)
                    next_node = bag.next_node()

                    if next_node is None:
                        bag.mark_delivered(self.time)
                        continue

                    conveyor = self.airport.get_conveyor(
                        node_id,
                        next_node
                    )

                edge = (node_id, next_node)
                used = used_capacity.get(edge, 0)

                if used >= conveyor.capacity:
                    remaining.append(bag)
                    continue

                used_capacity[edge] = used + 1

                bag.status = BaggageStatus.IN_TRANSIT

                self.in_transit.append((
                    self.time + conveyor.travel_time,
                    bag,
                    next_node
                ))

            self.ready_to_depart[node_id] = remaining

    def start_processing(self):
        for node_id, queue in self.station_queues.items():
            if node_id in self.processing:
                continue

            if queue.is_empty():
                continue

            bag = queue.dequeue()
            bag.status = BaggageStatus.PROCESSING

            processing_time = self.airport.nodes[
                node_id
            ].processing_time

            self.processing[node_id] = (
                self.time + processing_time,
                bag
            )

    def is_finished(self):
        return all(
            bag.status in (
                BaggageStatus.DELIVERED,
                BaggageStatus.LOST
            )
            for bag in self.bags
        )

    def run(self, max_time=10000):
        while not self.is_finished() and self.time < max_time:
            self.process_arrivals()
            self.finish_processing()
            self.dispatch_bags()
            self.start_processing()

            self.time += 1

        return self.get_statistics()

    def get_statistics(self):
        delivered = [
            bag for bag in self.bags
            if bag.status == BaggageStatus.DELIVERED
        ]

        lost = [
            bag for bag in self.bags
            if bag.status == BaggageStatus.LOST
        ]

        average_time = (
            sum(bag.delivery_time - bag.arrival_time
                for bag in delivered) / len(delivered)
            if delivered else 0
        )

        return {
            "total_bags": len(self.bags),
            "delivered": len(delivered),
            "lost": len(lost),
            "incomplete": len(self.bags) - len(delivered) - len(lost),
            "average_delivery_time": round(average_time, 2),
            "simulation_time": self.time
        }
