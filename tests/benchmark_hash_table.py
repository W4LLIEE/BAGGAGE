# Compare finding a bag by ID: custom hash table vs scanning a list.

import random
import time
 
from core.hash_table import HashTable
 
 
def benchmark(n, lookups=2000):
    ids = [f"BAG-{i:05}" for i in range(n)]
 
    table = HashTable()
    for bag_id in ids:
        table.put(bag_id, bag_id)
 
    bag_list = [(bag_id, bag_id) for bag_id in ids]
    targets = random.Random(1).choices(ids, k=lookups)
 
    start = time.perf_counter()
    for target in targets:
        table.get(target)
    hash_time = time.perf_counter() - start
 
    start = time.perf_counter()
    for target in targets:
        for key, value in bag_list:
            if key == target:
                break
    list_time = time.perf_counter() - start
 
    return hash_time, list_time
 
 
if __name__ == "__main__":
    print(f"{'bags':>8} | {'hash table (s)':>14} | {'list scan (s)':>13} | speedup")
    print("-" * 56)
 
    for n in (100, 1000, 5000, 10000):
        h, l = benchmark(n)
        print(f"{n:>8} | {h:>14.5f} | {l:>13.5f} | {l / h:>6.0f}x")
 