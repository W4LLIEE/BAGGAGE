# BAGGAGE
### Airport Baggage Routing and Management Simulation

BAGGAGE is a Python desktop application that simulates how luggage moves through an airport conveyor network. It was developed as a Data Structures and Algorithms project to demonstrate how graphs, heaps, queues, hash maps, and shortest-path algorithms can solve a practical routing and scheduling problem.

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

## Data Structures and Algorithms

The project uses custom data structure implementations alongside graph-based routing.

| Structure / Algorithm | How it is used |
|---|---|
| Graph with adjacency list | Stores airport stations and their outgoing conveyor connections. |
| Dijkstra's algorithm | Finds a minimum-cost available route to a bag's destination. |
| Binary min-heap | Supports Dijkstra's priority ordering and schedules baggage arrivals. |
| Priority queue | Selects station waiting baggage by priority; equal-priority bags retain arrival order. |
| Hash map | Stores baggage records by unique bag ID for efficient lookup. |
| Linked-list queue | Provides a separate FIFO queue implementation. |

### Routing Cost

The route cost includes both conveyor travel time and the processing time at the next station:

`new cost = current cost + conveyor travel time + next station processing time`

Unavailable stations and conveyors are excluded from route calculation. If a bag's remaining route becomes unusable, the simulation attempts to calculate a new route from its current station.

### Baggage Priorities

Bags are assigned one of three priority levels:
- **1 — High**
- **2 — Normal**
- **3 — Low**

The baggage priority queue stores entries as `(priority, insertion_counter, bag)`. The insertion counter preserves FIFO order among bags with equal priority.

### Complexity Overview

Let `V` be the number of stations, `E` the number of conveyor connections, and `n` the number of stored items.

| Operation | Time complexity |
|---|---|
| Read adjacency-list neighbors | `O(degree(v))` |
| Min-heap insert / remove minimum | `O(log n)` |
| Min-heap peek | `O(1)` |
| Priority-queue enqueue / dequeue | `O(log n)` |
| Hash-map lookup (average) | `O(1)` |
| Linked-list queue enqueue / dequeue / peek | `O(1)` |
| Dijkstra with a binary min-heap | `O((V + E) log V)` |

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
│   ├── test_priority_queue.py
│   ├── test_queue.py
│   ├── test_routing.py
│   ├── test_simulation.py
│   └── test_simulation_scenarios.py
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

Run the automated simulation scenario tests with:

```bash
python -m unittest discover -s tests -p "test_simulation_scenarios.py" -v
```

The scenario suite covers:

1. **Deterministic generation:** A fixed random seed produces the same baggage dataset.
2. **Mid-simulation rerouting:** Bags can still reach their destination after a conveyor failure.
3. **Conveyor congestion:** Restricted conveyor capacity causes waiting while bags are still delivered.
4. **Combined stress scenario:** Runs 1,000 bags with reduced conveyor capacities and a mid-simulation conveyor failure. It checks delivery outcomes, rerouting, congestion, time accounting, and baggage tracking consistency.

Other files in `tests/` contain standalone demonstrations of individual components, such as baggage management, graph operations, routing, heaps, and queues. They can be run individually, for example:

```bash
python -m tests.test_routing
python -m tests.test_priority_queue
python -m tests.test_queue
```

## Project Status

The project includes the simulation engine, custom data structures, Dijkstra routing, failure handling and rerouting, automated scenario tests, interactive visualization, analytics, random airport generation, and a custom Airport Builder.

---

**Developed as an academic Data Structures and Algorithms project.**