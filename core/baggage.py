from dataclasses import dataclass, field
from enum import Enum


class BaggageStatus(Enum):
    WAITING = "waiting"
    PROCESSING = "processing"
    BLOCKED = "blocked"
    IN_TRANSIT = "in_transit"
    DELIVERED = "delivered"
    LOST = "lost"


@dataclass
class Baggage:
    bag_id: str
    flight_id: str
    destination: str
    priority: int = 1

    current_node: str = ""
    status: BaggageStatus = BaggageStatus.WAITING

    route: list[str] = field(default_factory=list)
    route_index: int = 0

    arrival_time: float = 0
    delivery_time: float = 0

    station_wait_time: int = 0
    processing_time_total: int = 0
    conveyor_wait_time: int = 0
    transit_time_total: int = 0

    reroute_count: int = 0
    station_entry_time: float = 0

    def set_route(self, route):
        self.route = route
        self.route_index = 0

    def next_node(self):
        if self.route_index + 1 < len(self.route):
            return self.route[self.route_index + 1]

        return None

    def move_to(self, node_id):
        self.current_node = node_id
        self.route_index += 1

    def mark_delivered(self, current_time):
        self.status = BaggageStatus.DELIVERED
        self.delivery_time = current_time

    def total_time(self):
        return self.delivery_time - self.arrival_time


    def accounted_time(self):
        return (
            self.station_wait_time
            + self.processing_time_total
            + self.conveyor_wait_time
            + self.transit_time_total
        )

    def __str__(self):
        return (
            f"Bag {self.bag_id} | "
            f"Flight: {self.flight_id} | "
            f"Destination: {self.destination} | "
            f"Status: {self.status.value}"
        )
