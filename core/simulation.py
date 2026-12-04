from core.routing import dijkstra
from core.priority_queue import BaggagePriorityQueue
from core.baggage import BaggageStatus
from core.baggage_manager import BaggageManager
from core.min_heap import MinHeap


class BaggageSimulation:
    def __init__(self, airport):
        for node_id, node in airport.nodes.items():
            if node.processing_time < 1:
                raise ValueError(
                    f"Station {node_id} has processing_time "
                    f"{node.processing_time}; it must be at least 1 tick."
                )

        self.airport = airport
        self.time = 0
        self.congestion_waits = 0
        self.reroute_count = 0

        self.manager = BaggageManager()

        self.pending_arrivals = MinHeap()
        self._pending_counter = 0

        self.station_queues = {
            node_id: BaggagePriorityQueue()
            for node_id in airport.nodes
        }

        self.processing = {}
        self.in_transit = []
        self.pending_station_entries = []

        self.conveyor_load = {}
        self.peak_conveyor_load = {}

        self.station_bags_served = {n: 0 for n in airport.nodes}
        self.station_busy_ticks = {n: 0 for n in airport.nodes}
        self.station_blocked_ticks = {n: 0 for n in airport.nodes}
        self.station_peak_queue = {n: 0 for n in airport.nodes}

    @property
    def bags(self):
        return self.manager.get_all_bags()

    def add_bag(self, bag, start_node, release_time=None):

        if start_node not in self.airport.nodes:
            raise ValueError(f"Unknown start node: {start_node}")

        self.manager.register_bag(bag)
        bag.status = BaggageStatus.WAITING

        if release_time is None or release_time <= self.time:
            self._inject(bag, start_node)
        else:
            self.pending_arrivals.push(
                (release_time, self._pending_counter, bag, start_node)
            )
            self._pending_counter += 1


    def _inject(self, bag, start_node):
        bag.arrival_time = self.time
        bag.current_node = start_node

        path, _ = dijkstra(
            self.airport,
            start_node,
            bag.destination,
        )

        if path is None:
            bag.status = BaggageStatus.LOST
            return

        bag.set_route(path)

        if not self._enqueue_at_station(bag, start_node):
            bag.status = BaggageStatus.BLOCKED
            self.pending_station_entries.append((bag, start_node))

    def release_pending_arrivals(self):
        while (
            not self.pending_arrivals.is_empty()
            and self.pending_arrivals.peek()[0] <= self.time
        ):
            _, _, bag, start_node = self.pending_arrivals.pop()
            self._inject(bag, start_node)


    def _enqueue_at_station(self, bag, node_id):
        node = self.airport.nodes[node_id]
        queue = self.station_queues[node_id]

        if not node.available:
            return False

        if queue.size() >= node.queue_capacity:
            return False

        bag.status = BaggageStatus.WAITING
        bag.current_node = node_id
        bag.station_entry_time = self.time

        queue.enqueue(bag)

        if queue.size() > self.station_peak_queue[node_id]:
            self.station_peak_queue[node_id] = queue.size()

        return True

    def process_pending_station_entries(self):
        remaining = []

        for bag, node_id in self.pending_station_entries:
            if not self._enqueue_at_station(bag, node_id):
                bag.station_wait_time += 1
                remaining.append((bag, node_id))

        self.pending_station_entries = remaining

    def process_arrivals(self):
        remaining = []

        for entry in self.in_transit:
            arrival_time, bag, source, destination = entry

            if arrival_time > self.time:
                remaining.append(entry)
                continue

            queue = self.station_queues[destination]
            node = self.airport.nodes[destination]

            # Keep the bag at the conveyor exit until the
            # destination station can accept it.
            if (
                not node.available
                or queue.size() >= node.queue_capacity
            ):
                bag.conveyor_wait_time += 1
                self.congestion_waits += 1
                remaining.append(entry)
                continue

            self.conveyor_load[(source, destination)] -= 1
            bag.move_to(destination)
            self._enqueue_at_station(bag, destination)

        self.in_transit = remaining


    def finish_processing(self):
        """Deliver bags whose service at their destination is complete."""
        for node_id, (finish_time, bag) in list(self.processing.items()):
            if finish_time <= self.time and node_id == bag.destination:
                bag.mark_delivered(self.time)
                del self.processing[node_id]


    def dispatch_bags(self):
        for node_id, (finish_time, bag) in list(self.processing.items()):
            if finish_time > self.time:
                continue

            # Check the whole remaining route; reroute if a conveyor died.
            if not self._ensure_usable_route(bag, node_id):
                bag.status = BaggageStatus.LOST
                del self.processing[node_id]
                continue

            next_node = bag.next_node()
            edge = (node_id, next_node)
            conveyor = self.airport.get_conveyor(node_id, next_node)

            if self.conveyor_load.get(edge, 0) >= conveyor.capacity:
                # Full: the bag stays in the station and blocks it.
                bag.status = BaggageStatus.BLOCKED
                bag.conveyor_wait_time += 1
                self.congestion_waits += 1
                self.station_blocked_ticks[node_id] += 1
                continue

            load = self.conveyor_load.get(edge, 0) + 1
            self.conveyor_load[edge] = load

            if load > self.peak_conveyor_load.get(edge, 0):
                self.peak_conveyor_load[edge] = load

            bag.status = BaggageStatus.IN_TRANSIT
            bag.transit_time_total += conveyor.travel_time

            self.in_transit.append((
                self.time + conveyor.travel_time,
                bag,
                node_id,
                next_node
            ))

            del self.processing[node_id]

    def start_processing(self):
        for node_id, queue in self.station_queues.items():
            node = self.airport.nodes[node_id]

            if not node.available:
                continue

            if node_id in self.processing or queue.is_empty():
                continue

            bag = queue.dequeue()
            bag.status = BaggageStatus.PROCESSING

            processing_time = node.processing_time

            bag.station_wait_time += self.time - bag.station_entry_time
            bag.processing_time_total += processing_time
            self.station_bags_served[node_id] += 1

            self.processing[node_id] = (
                self.time + processing_time,
                bag,
            )

    def _record_tick(self):
        for node_id in self.processing:
            self.station_busy_ticks[node_id] += 1


    def step(self):
        self.release_pending_arrivals()
        self.process_arrivals()
        self.finish_processing()
        self.dispatch_bags()
        self.start_processing()
        self.process_pending_station_entries()
        self._record_tick()
        self.time += 1

    def _ensure_usable_route(self, bag, node_id):
        """Make sure the remaining route only uses available conveyors."""
        if bag.route[bag.route_index] != node_id:
            raise RuntimeError(
                f"Route index out of sync for {bag.bag_id}: at {node_id} "
                f"but route[{bag.route_index}] is "
                f"{bag.route[bag.route_index]}"
            )

        if self._remaining_route_is_available(bag):
            return True

        path, _ = dijkstra(self.airport, node_id, bag.destination)

        if path is None:
            return False

        bag.set_route(path)
        bag.reroute_count += 1
        self.reroute_count += 1
        return True


    def _remaining_route_is_available(self, bag):
        for i in range(bag.route_index, len(bag.route)):
            node_id = bag.route[i]

            if not self.airport.nodes[node_id].available:
                return False

            if i == len(bag.route) - 1:
                continue

            conveyor = self.airport.get_conveyor(
                node_id,
                bag.route[i + 1],
            )

            if conveyor is None or not conveyor.available:
                return False

        return True

    def is_finished(self):
        return all(
            bag.status in (BaggageStatus.DELIVERED, BaggageStatus.LOST)
            for bag in self.manager.get_all_bags()
        )


    def run(self, max_time=10000):
        while not self.is_finished() and self.time < max_time:
            self.step()

        return self.get_statistics()

    def get_station_report(self):
        report = {}

        for node_id in self.airport.nodes:
            report[node_id] = {
                "served": self.station_bags_served[node_id],
                "busy_ticks": self.station_busy_ticks[node_id],
                "blocked_ticks": self.station_blocked_ticks[node_id],
                "utilization": round(
                    self.station_busy_ticks[node_id] / max(self.time, 1), 3
                ),
                "peak_queue": self.station_peak_queue[node_id],
            }

        return report

    def get_statistics(self):
        all_bags = self.manager.get_all_bags()
        delivered = self.manager.get_bags_by_status(BaggageStatus.DELIVERED)
        lost = self.manager.get_bags_by_status(BaggageStatus.LOST)

        delivery_times = [bag.total_time() for bag in delivered]
        n = len(delivered)

        def average(values):
            return round(sum(values) / len(values), 2) if values else 0

        by_priority = {}
        for bag in delivered:
            by_priority.setdefault(bag.priority, []).append(bag.total_time())

        busiest = max(
            self.airport.nodes,
            key=lambda node_id: self.station_busy_ticks[node_id]
        )

        return {
            "total_bags": len(all_bags),
            "delivered": n,
            "lost": len(lost),
            "incomplete": len(all_bags) - n - len(lost),
            "average_delivery_time": average(delivery_times),
            "minimum_delivery_time": min(delivery_times, default=0),
            "maximum_delivery_time": max(delivery_times, default=0),
            "total_delivery_time": sum(delivery_times),
            "makespan": max((bag.delivery_time for bag in delivered), default=0),
            "simulation_time": self.time,
            "congestion_waits": self.congestion_waits,
            "reroutes": self.reroute_count,
            "average_station_wait": average([b.station_wait_time for b in delivered]),
            "average_processing_time": average([b.processing_time_total for b in delivered]),
            "average_conveyor_wait": average([b.conveyor_wait_time for b in delivered]),
            "average_transit_time": average([b.transit_time_total for b in delivered]),
            "total_station_wait": sum(b.station_wait_time for b in delivered),
            "total_conveyor_wait": sum(b.conveyor_wait_time for b in delivered),
            "unaccounted_time": sum(
                b.total_time() - b.accounted_time() for b in delivered
            ),
            "average_delivery_by_priority": {
                priority: average(times)
                for priority, times in sorted(by_priority.items())
            },
            "bottleneck_station": busiest,
            "bottleneck_utilization": self.get_station_report()[busiest]["utilization"],
        }

    def locate_bags(self):
        """Map bag_id -> list of places the bag is currently tracked."""
        locations = {}

        def register(bag, location):
            locations.setdefault(bag.bag_id, []).append(location)

        for _, _, bag, node_id in self.pending_arrivals.heap:
            register(bag, f"pending:{node_id}")

        for bag, node_id in self.pending_station_entries:
            register(bag, f"pending_station:{node_id}")

        for node_id, queue in self.station_queues.items():
            for _, _, bag in queue.heap.heap:
                register(bag, f"queue:{node_id}")

        for node_id, (_, bag) in self.processing.items():
            register(bag, f"station:{node_id}")

        for _, bag, source, destination in self.in_transit:
            register(bag, f"conveyor:{source}->{destination}")

        return locations


    def check_duplicates(self):
        """Bags tracked in more than one place at once."""
        return {
            bag_id: places
            for bag_id, places in self.locate_bags().items()
            if len(places) > 1
        }


    def check_orphans(self):
        """Unfinished bags that are tracked nowhere."""
        located = self.locate_bags()

        return [
            bag.bag_id
            for bag in self.manager.get_all_bags()
            if bag.status not in (BaggageStatus.DELIVERED, BaggageStatus.LOST)
            and bag.bag_id not in located
        ]
