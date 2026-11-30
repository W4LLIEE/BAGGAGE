from core.baggage import Baggage
from core.queue import BaggageQueue

queue = BaggageQueue()

for i in range(1, 4):
    queue.enqueue(
        Baggage(f"BAG-{i:03}", "TK-1923", "MAKE-01")
    )

print("Queue size:", queue.size())
print("First bag:", queue.peek().bag_id)

while not queue.is_empty():
    bag = queue.dequeue()
    print("Processed:", bag.bag_id)

print("Queue empty:", queue.is_empty())