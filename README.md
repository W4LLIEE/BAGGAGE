# BAGGAGE
### Airport Baggage Routing and Management Simulation

BAGGAGE is a Python-based airport baggage handling simulation built to demonstrate the practical use of **data structures and algorithms**.

It models baggage moving through an airport conveyor network, from check-in stations to flight loading areas. The simulation handles routing, priority-based processing, conveyor capacity, congestion, and equipment failures.

The project also includes a graphical interface for visualizing the airport network and observing baggage movement in real time.

## Features

### Airport Simulation
- Simulates an airport network containing **20 stations and 24 conveyor routes**.
- Generates baggage with different destinations and priorities.
- Supports configurable baggage count and arrival rate.
- Models station processing times and limited conveyor capacity.
- Detects unavailable conveyors and reroutes baggage when possible.
- Tracks baggage status throughout the simulation.

### Graphical Interface
- Interactive airport network visualization.
- Animated baggage movement along conveyors.
- Different colors for baggage destinations and priority levels.
- Live statistics for delivered, waiting, processing, in-transit, blocked, and lost baggage.
- Select stations and conveyors to inspect their properties.
- Adjustable simulation speed, with start, pause, and reset controls.
- Zoom in and out of the airport network.

### Performance Analysis
The simulation records:
- Average, minimum, and maximum delivery time.
- Station waiting, processing, and conveyor transit times.
- Congestion events and successful reroutes.
- Station utilization and bottleneck identification.
- Delivery times grouped by baggage priority.
- Baggage tracking consistency checks.

## Data Structures and Algorithms

A central goal of BAGGAGE is to implement and demonstrate fundamental data structures and algorithms in a realistic environment.

| Structure / Algorithm | Application |
|---|---|
| Graph (Adjacency List) | Represents airport stations and conveyor connections |
| Dijkstra's Algorithm | Finds routes using conveyor travel and station processing times |
| Binary Min-Heap | Efficiently schedules pending baggage arrivals and supports priority operations |
| Priority Queue | Processes baggage according to priority |
| Hash Map | Stores and retrieves baggage records by ID |
| Linked List Queue | Implements FIFO queue operations |

The project includes custom implementations of the heap, priority queue, linked-list queue, and graph-based routing logic.

## Airport Network

The simulated airport contains several types of stations:

- Check-in stations
- Induction stations
- Security scanners
- Junctions
- Sorting machines
- Flight loading stations

Each conveyor has a travel time, capacity, and availability status. Each station has an associated processing time.

When a conveyor becomes unavailable, the simulation checks whether the current route is still usable and attempts to find an alternative route.

## Project Structure

```text
BAGGAGE/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── window.py
│   ├── simulation_view.py
│   └── airport_scene.py
├── core/
│   ├── airport.py
│   ├── baggage.py
│   ├── baggage_manager.py
│   ├── generator.py
│   ├── graph.py
│   ├── min_heap.py
│   ├── priority_queue.py
│   ├── queue.py
│   ├── routing.py
│   └── simulation.py
├── tests/
│   ├── __init__.py
│   ├── test_baggage.py
│   ├── test_baggage_manager.py
│   ├── test_graph.py
│   ├── test_priority_queue.py
│   ├── test_queue.py
│   ├── test_routing.py
│   ├── test_simulation.py
│   └── test_simulation_scenarios.py
├── main.py
├── requirements.txt
└── README.md
```

## Requirements

- Python 3
- PySide6 6.12.1

The core simulation and its data structures use Python's standard library. PySide6 is required for the graphical interface.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/W4LLIEE/BAGGAGE.git
cd BAGGAGE
```

### 2. Create a Virtual Environment (Recommended)

```bash
python -m venv .venv
```

Activate it:

**Linux / macOS**
```bash
source .venv/bin/activate
```

**Windows**
```bash
.venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Launch the Application

```bash
python -m app.main
```

This launches the BAGGAGE graphical interface. Open the Simulation tab to configure and run a baggage handling simulation.

## Running Tests

### Automated Scenario Tests

```bash
python -m unittest discover -s tests -p "test_simulation_scenarios.py" -v
```

The automated suite currently covers four scenarios:

1. **Deterministic Generation:** Verifies that a fixed random seed produces identical baggage datasets.
2. **Mid-Simulation Rerouting:** Tests whether baggage can reach its destination after a conveyor failure.
3. **Conveyor Congestion:** Tests baggage handling when conveyor capacity is restricted.
4. **Combined Stress Scenario:** Simulates 1,000 bags with reduced conveyor capacities and a mid-simulation failure.

### Individual Demonstrations

The other scripts in `tests/` demonstrate individual components. For example:

```bash
python -m tests.test_simulation
python -m tests.test_routing
python -m tests.test_priority_queue
```

These are standalone demonstrations, not part of the automated `unittest` suite.

## Future Development

Planned improvements include:

- **Data Structure Lab:** Switch between alternative data structures and algorithms to compare their performance and effects on simulation behavior.
- **Algorithm Benchmarking:** Compare execution time, operation counts, memory usage, and simulation outcomes using consistent scenarios.
- **Airport Builder:** Create and customize airport networks.
- **Random Network Generation:** Generate different airport layouts and network configurations.
- **Expanded Analytics:** Visualize bottlenecks, congestion, throughput, and algorithm comparisons.

## Project Status

The core simulation engine, custom data structures, routing logic, scenario tests, and initial graphical interface have been implemented.

The Analytics tab and planned comparison and airport-building tools are still under development.

---

**Developed as an academic Data Structures and Algorithms project.**