# BAGGAGE
### Airport Baggage Routing and Management Simulation

BAGGAGE is a Python desktop application that simulates how luggage moves through an airport conveyor network. It was developed as a Data Structures and Algorithms project to demonstrate how graphs, heaps, queues, hash tables, and shortest-path algorithms can solve a practical routing and scheduling problem.

Bags travel from check-in stations to their assigned flight-loading stations. The simulation accounts for conveyor travel times and capacities, station processing times, baggage priorities, congestion, and equipment failures.

## Features

### 1. Airport Simulation
- Run baggage simulations with a configurable number of bags and arrival rate.
- Generate baggage with random check-in stations, flight destinations, and priority levels.
- Model station processing times, queue capacities, and conveyor travel times and capacities.
- Start, pause, reset, and adjust simulation speed.
- Select stations and conveyors to inspect their properties.
- Take stations or conveyors offline and bring them back online.
- Automatically check remaining routes and reroute baggage when a route becomes unavailable.
- Track baggage states: waiting, processing, in transit, blocked, delivered, and lost.

### 2. Airport Network Generation and Building
- **Default airport:** Start with a predefined network of 20 stations and 24 conveyor connections.
- **Random airport generation:** Generate layered airport layouts with varying station counts, processing times, queue capacities, conveyor travel times, and capacities.
- **Reproducible maps:** Enter a map seed to generate the same random layout again; use the random setting for a new layout.
- **Airport Builder:** Create a network from scratch by placing stations and connecting them with directed conveyors.
- Edit station and conveyor properties, remove selected elements, validate the network, and load the built airport into the simulation.

### 3. Visualization
- Interactive airport network with zoom controls and selectable stations and conveyors.
- Animated baggage markers while bags travel along conveyors.
- Each loading destination has a distinct color; baggage uses the matching destination color so its target can be identified visually.
- Baggage priority is also indicated on travelling markers.
- Live simulation counters for total, delivered, waiting, processing, in-transit, blocked, and lost bags.
- Visual status changes for unavailable stations and conveyors.

### 4. Analytics
The Analytics tab summarizes the current simulation, including:
- Total bags, delivered bags, delivery rate, lost bags, and simulation time.
- Average, minimum, and maximum delivery time.
- Average delivery time grouped by baggage priority.
- Delivery-time breakdown: station waiting, station processing, conveyor waiting, and conveyor transit.
- Station-level bags served, utilization, peak queue length, and blocked ticks.
- Busiest station, congestion waits, and successful reroutes.

### 5. Performance Benchmarks
Standalone scripts in `tests/` measure each custom data structure against a simpler alternative, and compare priority-queue and FIFO station queues inside the full simulation. See [Performance Comparison](#performance-comparison).

## Data Structures and Algorithms

All core data structures are implemented from scratch in this project, without relying on built-in library structures for their behavior.

| Structure / Algorithm | File | How it is used |
|---|---|---|
| Graph with adjacency list | `core/graph.py` | Stores airport stations and their outgoing conveyor connections. |
| Dijkstra's algorithm | `core/routing.py` | Finds a minimum-cost available route to a bag's destination. |
| Binary min-heap | `core/min_heap.py` | Supports Dijkstra's priority ordering and schedules baggage arrivals. |
| Priority queue | `core/priority_queue.py` | Selects station waiting baggage by priority; equal-priority bags retain arrival order. |
| Hash table (separate chaining) | `core/hash_table.py` | Stores baggage records by unique bag ID for fast lookup. |
| Linked-list queue | `core/queue.py` | FIFO queue; used as the alternative in the priority-versus-FIFO comparison. |

### Routing Cost

The route cost includes both conveyor travel time and the processing time at the next station:

`new cost = current cost + conveyor travel time + next station processing time`

Unavailable stations and conveyors are excluded from route calculation. If a bag's remaining route becomes unusable, the simulation attempts to calculate a new route from its current station.

```text
DIJKSTRA(graph, start, destination):
    if start or destination is unavailable: return NO ROUTE
    cost[all stations] = infinity;  cost[start] = 0
    heap = min-heap containing (0, start)

    while heap is not empty:
        (d, u) = heap.pop()                 // cheapest known station
        if d > cost[u]: continue            // outdated entry
        if u == destination: stop           // cost is now final

        for each available conveyor u -> v with available station v:
            newCost = d + conveyor.travelTime + v.processingTime
            if newCost < cost[v]:
                cost[v] = newCost
                previous[v] = u
                heap.push((newCost, v))

    if cost[destination] == infinity: return NO ROUTE
    follow previous[] from destination back to start, then reverse
```

### Baggage Priorities

Bags are assigned one of three priority levels:
- **1 — High**
- **2 — Normal**
- **3 — Low**

The baggage priority queue stores entries as `(priority, insertion_counter, bag)`. The insertion counter preserves FIFO order among bags with equal priority.

### Hash Table

`HashTable` stores baggage records by bag ID. It uses:
- **Hash function:** a djb2-style polynomial hash over the characters of the key, reduced to a bucket index.
- **Collision handling:** separate chaining; each bucket holds a linked list of the entries that hash to it.
- **Resizing:** when the load factor exceeds 0.75, the bucket array doubles and every entry is rehashed.

`BaggageManager` uses it to register, look up, and remove baggage records.

### Complexity Overview

Let `V` be the number of stations, `E` the number of conveyor connections, and `n` the number of stored items.

| Structure / operation | Time complexity | Space |
|---|---|---|
| Adjacency list: read neighbors | `O(degree(v))` | `O(V + E)` |
| Min-heap: insert / remove minimum | `O(log n)` | `O(n)` |
| Min-heap: peek | `O(1)` | |
| Priority queue: enqueue / dequeue | `O(log n)` | `O(n)` |
| Hash table: insert / find / delete | `O(1)` average, `O(n)` worst case | `O(n)` |
| Hash table: resize | `O(n)`, amortized `O(1)` per insert | |
| Linked-list queue: enqueue / dequeue / peek | `O(1)` | `O(n)` |
| Dijkstra with a binary min-heap | `O((V + E) log V)` | `O(V + E)` |

## Performance Comparison

Each custom structure was compared with a simpler alternative. Times below come from one run on one machine; run the scripts yourself for your own numbers.

**Hash table vs list scan** (find a bag by ID, 2,000 lookups):

| Bags | Hash table | List scan | Speedup |
|---|---|---|---|
| 100 | 0.0013 s | 0.0016 s | 1x |
| 1,000 | 0.0017 s | 0.0139 s | 8x |
| 5,000 | 0.0014 s | 0.0807 s | 57x |
| 10,000 | 0.0018 s | 0.1899 s | 103x |

**Min-heap vs unsorted list** (remove the minimum `n` times):

| n | Heap | List | Speedup |
|---|---|---|---|
| 500 | 0.0006 s | 0.0013 s | 2.3x |
| 2,000 | 0.0031 s | 0.0193 s | 6.2x |
| 5,000 | 0.0088 s | 0.1196 s | 13.6x |
| 10,000 | 0.0214 s | 0.4702 s | 22x |

**Linked-list queue vs `list.pop(0)`** (enqueue then dequeue `n` items):

| n | Linked queue | List | Speedup |
|---|---|---|---|
| 1,000 | 0.00025 s | 0.00006 s | 0.2x |
| 10,000 | 0.0025 s | 0.0052 s | 2.1x |
| 50,000 | 0.0142 s | 0.1813 s | 12.8x |
| 100,000 | 0.0332 s | 0.7288 s | 21.9x |

For small inputs Python's built-in list is faster, because it is implemented in C and shifting a short array is cheap. The linked-list queue wins only as `n` grows, which is the difference between measured speed on small inputs and growth rate in Big-O terms.

**Priority queue vs FIFO station queues** (the same 1,000 bags, seed 7, default airport):

| Metric | Priority queue | FIFO |
|---|---|---|
| Average delivery time | 776.44 | 776.43 |
| High priority (1) | 166.88 | 737.63 |
| Normal priority (2) | 773.79 | 773.60 |
| Low priority (3) | 1419.14 | 829.90 |

Priority scheduling does not make the airport faster overall; it decides which bags wait. High-priority bags are delivered about 4.4 times sooner, and low-priority bags wait about 71% longer.

## Project Structure

```text
BAGGAGE/
├── app/
│   ├── main.py
│   ├── window.py
│   ├── simulation_view.py
│   ├── analytics_view.py
│   ├── airport_scene.py
│   └── airport_builder.py
├── core/
│   ├── airport.py
│   ├── baggage.py
│   ├── baggage_manager.py
│   ├── generator.py
│   ├── graph.py
│   ├── hash_table.py
│   ├── map_generator.py
│   ├── min_heap.py
│   ├── priority_queue.py
│   ├── queue.py
│   ├── routing.py
│   └── simulation.py
├── tests/
│   ├── test_baggage.py
│   ├── test_baggage_manager.py
│   ├── test_graph.py
│   ├── test_hash_table.py
│   ├── test_priority_queue.py
│   ├── test_queue.py
│   ├── test_routing.py
│   ├── test_simulation.py
│   ├── test_simulation_scenarios.py
│   ├── benchmark_hash_table.py
│   └── benchmark_structures.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- PySide6 (version specified in `requirements.txt`)

The simulation engine and custom data structures use Python's standard library. PySide6 is required for the graphical interface.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/W4LLIEE/BAGGAGE.git
cd BAGGAGE
```

### 2. Create and Activate a Virtual Environment (Recommended)

```bash
python -m venv .venv
```

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bat
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m app.main
```

The application opens with three tabs: **Simulation**, **Analytics**, and **Airport Builder**. Start with the default airport, generate a random map, or build a custom airport before running a simulation.

## Testing

Run the automated tests from the project root:

```bash
python -m unittest discover -s tests -p "test_simulation_scenarios.py" -v
python -m unittest tests.test_hash_table -v
```

The simulation scenario suite covers:

1. **Deterministic generation:** A fixed random seed produces the same baggage dataset.
2. **Mid-simulation rerouting:** Bags can still reach their destination after a conveyor failure.
3. **Conveyor congestion:** Restricted conveyor capacity causes waiting while bags are still delivered.
4. **Combined stress scenario:** Runs 1,000 bags with all conveyor capacities reduced to 2 and a conveyor failure at tick 300. All 1,000 bags are delivered, with no lost bags, 342 reroutes, thousands of congestion waits, no unaccounted time, and no duplicated or orphaned baggage.

The hash table tests cover insertion, overwriting, missing keys, removal, forced collisions, and resizing with 5,000 entries.

Other files in `tests/` contain standalone demonstrations of individual components, such as baggage management, graph operations, routing, heaps, and queues. They can be run individually, for example:

```bash
python -m tests.test_routing
python -m tests.test_priority_queue
python -m tests.test_queue
```

### Benchmarks

```bash
python -m tests.benchmark_hash_table
python -m tests.benchmark_structures
```

`benchmark_hash_table` compares the hash table with a list scan. `benchmark_structures` compares the min-heap with an unsorted list, the linked-list queue with `list.pop(0)`, and priority-queue versus FIFO station queues in a full simulation.

## Known Limitations

- **Station failures:** If a station goes offline, bags already travelling on the conveyor into it keep waiting there, and the simulation may not finish on its own. Bags being processed at a station when it fails are marked lost.
- **Routing ignores congestion:** Dijkstra uses fixed travel and processing times, so in the default airport Scanner 2 is never chosen unless another route fails.
- **Priority starvation:** Priority scheduling has no aging, so low-priority bags wait longer when the airport is busy.
- **Random map validation:** The generator checks that each check-in can reach some loading station, not every one, so a rare generated map can contain check-in and loading pairs with no route.

## Project Status

The project includes the simulation engine, custom data structures (graph, min-heap, priority queue, hash table, linked-list queue), Dijkstra routing, failure handling and rerouting, automated tests, benchmarks, interactive visualization, analytics, random airport generation, and a custom Airport Builder.

---

**Developed as an academic Data Structures and Algorithms project.**