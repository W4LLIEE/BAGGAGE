from core.graph import AirportGraph, Node

def create_airport():
    airport = AirportGraph()

    # Check-in stations
    checkin_stations = [
        ("CI-01", "Check-in 1", (0, 0)),
        ("CI-02", "Check-in 2", (0, 2)),
        ("CI-03", "Check-in 3", (0, 6)),
        ("CI-04", "Check-in 4", (0, 8)),
    ]

    for node_id, name, position in checkin_stations:
        airport.add_node(
            Node(node_id, name, "checkin", 1, position)
        )

    # Induction stations
    induction_stations = [
        ("IND-A", "Induction A", (3, 1)),
        ("IND-B", "Induction B", (3, 7)),
    ]

    for node_id, name, position in induction_stations:
        airport.add_node(
            Node(node_id, name, "induction", 2, position)
        )

    # Security scanners
    scanners = [
        ("SCR-01", "Scanner 1", (6, 0)),
        ("SCR-02", "Scanner 2", (6, 4)),
        ("SCR-03", "Scanner 3", (6, 8)),
    ]

    for node_id, name, position in scanners:
        airport.add_node(
            Node(node_id, name, "scanner", 3, position)
        )


    # Merging junctions
    junctions = [
        ("JCT-01", "Junction 1", (9, 1)),
        ("JCT-02", "Junction 2", (9, 7)),
        ("JCT-03", "Junction 3", (15, 1)),
        ("JCT-04", "Junction 4", (15, 7)),
    ]

    for node_id, name, position in junctions:
        airport.add_node(
            Node(node_id, name, "junction", 1, position)
        )

    # Sorting machines
    sorters = [
        ("SORT-A", "Sorter A", (12, 0)),
        ("SORT-B", "Sorter B", (12, 4)),
        ("SORT-C", "Sorter C", (12, 8)),
    ]

    for node_id, name, position in sorters:
        airport.add_node(
            Node(node_id, name, "sorter", 2, position)
        )


    # Flight loading stations
    loading_stations = [
        ("MAKE-01", "Flight Loading A1", (18, 0)),
        ("MAKE-02", "Flight Loading A2", (18, 2)),
        ("MAKE-03", "Flight Loading B1", (18, 6)),
        ("MAKE-04", "Flight Loading B2", (18, 8)),
    ]

    for node_id, name, position in loading_stations:
        airport.add_node(
            Node(node_id, name, "loading", 1, position)
        )

    # Conveyor connections: source, destination, travel time, capacity
    conveyors = [
        # Check-in -> Induction
        ("CI-01", "IND-A", 2, 8),
        ("CI-02", "IND-A", 2, 8),
        ("CI-03", "IND-B", 2, 8),
        ("CI-04", "IND-B", 2, 8),

        # Induction -> Security
        ("IND-A", "SCR-01", 3, 10),
        ("IND-A", "SCR-02", 4, 10),
        ("IND-B", "SCR-02", 4, 10),
        ("IND-B", "SCR-03", 3, 10),

        # Security -> Junctions
        ("SCR-01", "JCT-01", 2, 8),
        ("SCR-02", "JCT-01", 2, 8),
        ("SCR-02", "JCT-02", 3, 8),
        ("SCR-03", "JCT-02", 2, 8),

        # Junctions -> Sorters
        ("JCT-01", "SORT-A", 2, 6),
        ("JCT-01", "SORT-B", 3, 6),
        ("JCT-02", "SORT-B", 2, 6),
        ("JCT-02", "SORT-C", 2, 6),

        # Sorters -> Final junctions
        ("SORT-A", "JCT-03", 3, 8),
        ("SORT-B", "JCT-03", 2, 8),
        ("SORT-B", "JCT-04", 3, 8),
        ("SORT-C", "JCT-04", 2, 8),

        # Final junctions -> Flight loading
        ("JCT-03", "MAKE-01", 2, 10),
        ("JCT-03", "MAKE-02", 3, 10),
        ("JCT-04", "MAKE-03", 2, 10),
        ("JCT-04", "MAKE-04", 3, 10),
    ]

    for source, destination, time, capacity in conveyors:
        airport.add_conveyor(source, destination, time, capacity)

    return airport

