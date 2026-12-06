# Benchmarks comparing each custom structure with a simpler alternative.

import time

from core.airport import create_airport
from core.baggage import Baggage
from core.generator import generate_bags
from core.min_heap import MinHeap
from core.queue import BaggageQueue
from core.simulation import BaggageSimulation


def best_of(fn, repeats=3):
    """Run fn a few times and keep the fastest time, to reduce noise."""
    times = []

    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        times.append(time.perf_counter() - start)

    return min(times)


# 1. Min-heap vs unsorted list: remove the smallest item n times.
def heap_vs_list(n):
    values = [(i * 7919) % n for i in range(n)]  # scrambled, deterministic

    def with_heap():
        heap = MinHeap()
        for v in values:
            heap.push(v)
        while not heap.is_empty():
            heap.pop()

    def with_list():
        items = list(values)
        while items:
            smallest = min(items)   # O(n) scan every time
            items.remove(smallest)  # another O(n)

    return best_of(with_heap), best_of(with_list)


# 2. Linked-list queue vs Python list: enqueue n items, then dequeue them all.
def queue_vs_list(n):
    def with_linked_queue():
        queue = BaggageQueue()
        for i in range(n):
            queue.enqueue(i)
        while not queue.is_empty():
            queue.dequeue()

    def with_list():
        items = []
        for i in range(n):
            items.append(i)
        while items:
            items.pop(0)  # shifts every remaining element: O(n)

    return best_of(with_linked_queue), best_of(with_list)


# 3. Whole simulation: priority-queue stations vs plain FIFO stations.
def simulation_comparison(bag_count=1000, seed=7):
    results = {}

    for label in ("priority queue", "FIFO queue"):
        airport = create_airport()
        sim = BaggageSimulation(airport)

        if label == "FIFO queue":
            sim.station_queues = {
                node_id: BaggageQueue() for node_id in airport.nodes
            }

        for bag, start in generate_bags(bag_count, airport, seed=seed):
            sim.add_bag(bag, start)

        stats = sim.run()
        results[label] = stats

    return results


if __name__ == "__main__":
    print("\n1) Remove the minimum n times: MinHeap vs unsorted list")
    print(f"{'n':>8} | {'heap (s)':>10} | {'list (s)':>10} | speedup")
    print("-" * 46)
    for n in (500, 2000, 5000, 10000):
        h, l = heap_vs_list(n)
        print(f"{n:>8} | {h:>10.5f} | {l:>10.5f} | {l / h:>6.1f}x")

    print("\n2) Enqueue + dequeue n items: linked-list queue vs list.pop(0)")
    print(f"{'n':>8} | {'linked (s)':>10} | {'list (s)':>10} | speedup")
    print("-" * 46)
    for n in (1000, 10000, 50000, 100000):
        q, l = queue_vs_list(n)
        print(f"{n:>8} | {q:>10.5f} | {l:>10.5f} | {l / q:>6.1f}x")

    print("\n3) Same 1000-bag simulation: station queues compared")
    res = simulation_comparison()
    print(f"{"metric":<36} | {'priority queue':>14} | {'FIFO queue':>10}")
    print("-" * 68)
    rows = [
        ("average delivery time", "average_delivery_time"),
        ("maximum delivery time", "maximum_delivery_time"),
        ("total simulation time", "simulation_time"),
    ]
    for name, key in rows:
        print(f"{name:<36} | {res['priority queue'][key]:>14} | {res['FIFO queue'][key]:>10}")
    for p, label in ((1, "High"), (2, "Normal"), (3, "Low")):
        a = res["priority queue"]["average_delivery_by_priority"].get(p, 0)
        b = res["FIFO queue"]["average_delivery_by_priority"].get(p, 0)
        print(f"{'avg delivery, priority ' + str(p) + ' (' + label + ')':<36} | {a:>14} | {b:>10}")