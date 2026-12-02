# BAGGAGE
### Airport Baggage Routing and Management Simulation

BAGGAGE is a Python-based simulation of an automated airport baggage handling system. It models how luggage moves through an airport conveyor network, from check-in stations to flight loading areas.

The project demonstrates how data structures and algorithms can solve practical logistics problems, including route optimization, priority-based baggage handling, conveyor congestion, equipment failures, and performance analysis.

## Features

- **Airport Network Simulation:** Models a directed network of 20 stations connected by 24 conveyor routes.
- **Intelligent Routing:** Uses Dijkstra's algorithm to find efficient routes based on conveyor travel times and station processing times.
- **Priority-Based Handling:** Assigns different priorities to baggage and manages processing order accordingly.
- **Conveyor Capacity Management:** Simulates limited conveyor capacity and handles congestion.
- **Failure Detection and Rerouting:** Handles unavailable conveyors by finding alternative routes when possible.
- **Baggage Tracking:** Tracks baggage status, current location, and movement throughout the simulation.
- **Performance Analysis:** Collects delivery times, waiting times, congestion events, rerouting statistics, and station utilization.
- **Automated Testing:** Includes tests for deterministic generation, rerouting, congestion, and combined stress scenarios.

## Data Structures and Algorithms

A major goal of BAGGAGE is to implement and apply fundamental data structures and algorithms to a realistic simulation.

| Data Structure / Algorithm | Application |
|---|---|
| Graph (Adjacency List) | Represents the airport network and conveyor connections |
| Dijkstra's Algorithm | Finds efficient routes between stations |
| Binary Min-Heap | Schedules baggage arrivals by release time |
| Priority Queue | Selects baggage for processing based on priority |
| Hash Map | Stores and retrieves baggage records efficiently |
| Queue | Manages baggage waiting at individual stations |

These structures are implemented within the project rather than relying entirely on Python's built-in equivalents.

## Airport Network

The simulated airport consists of 20 nodes divided into several station types:

- Check-in stations
- Induction stations
- Security scanners
- Junctions
- Sorting stations
- Flight loading areas

Each conveyor has its own travel time, capacity, and availability status. Each station also has a processing time.

This network allows the simulation to model baggage movement, processing delays, capacity limitations, and alternative routing paths.

## Simulation and Performance Metrics

The simulation collects statistics to evaluate the performance of the baggage handling system.

Tracked metrics include:

- Total, delivered, lost, and incomplete baggage
- Average, minimum, and maximum delivery time
- Total delivery time and simulation makespan
- Average station waiting time
- Average conveyor waiting time
- Processing and transit time
- Number of congestion events
- Number of successful reroutes
- Average delivery time by baggage priority
- Station utilization and bottleneck identification

The simulation also includes consistency checks to detect duplicate or untracked baggage.

## Project Structure

```text
BAGGAGE/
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
│   └── test_simulation_scenarios.py
├── experiments/
├── visualization/
├── main.py
├── test_baggage.py
├── test_baggage_manager.py
├── test_graph.py
├── test_priority_queue.py
├── test_queue.py
├── test_routing.py
├── test_simulation.py
└── README.md
```

## Requirements

- Python 3
- No external Python packages are required for the core simulation or automated tests.

## Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/W4LLIEE/BAGGAGE.git
cd BAGGAGE
```

### 2. Run the Airport Network Demonstration

```bash
python main.py
```

This initializes and displays the airport network and demonstrates conveyor failure handling.

### 3. Run the 1,000-Bag Simulation

```bash
python test_simulation.py
```

This generates 1,000 baggage items, runs the simulation, and prints the resulting performance statistics.

## Running Automated Tests

Run the simulation scenario tests using Python's built-in `unittest` framework:

```bash
python -m unittest discover -s tests -v
```

The automated tests cover four scenarios:

1. **Deterministic Generation:** Verifies that using the same random seed produces identical baggage datasets.
2. **Mid-Simulation Rerouting:** Disables a conveyor while baggage is being processed and verifies that an alternative route can deliver the baggage.
3. **Conveyor Congestion:** Tests baggage movement when conveyor capacity is restricted.
4. **Combined Stress Scenario:** Simulates 1,000 bags with reduced conveyor capacities and a mid-simulation conveyor failure.

## Technology

- **Programming Language:** Python
- **Version Control:** Git and GitHub
- **Testing Framework:** Python `unittest`

## Project Status

The core airport network, custom data structures, routing algorithms, baggage management system, and simulation engine have been implemented.

The project is being developed as an academic Data Structures and Algorithms engineering project.

---

**Developed as an academic engineering project.**