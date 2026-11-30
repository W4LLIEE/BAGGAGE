from core.baggage import Baggage
from core.priority_queue import BaggagePriorityQueue

queue = BaggagePriorityQueue()

bags = [
    Baggage("BAG-001", "TK-1923", "MAKE-01", 3),
    Baggage("BAG-002", "TK-1923", "MAKE-01", 1),
    Baggage("BAG-003", "TK-1923", "MAKE-01", 2),
    Baggage("BAG-004", "TK-1923", "MAKE-01", 1),
]

for bag in bags:
    queue.enqueue(bag)

while not queue.is_empty():
    bag = queue.dequeue()
    print(f"{bag.bag_id} | Priority: {bag.priority}")
