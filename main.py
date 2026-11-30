
from core.airport import create_airport


def main():
    airport = create_airport()

    print("BAGGAGE - AIRPORT NETWORK")
    airport.display()

    # Test a conveyor failure
    print("\nTesting conveyor failure...")

    airport.set_conveyor_status("JCT-01", "SORT-A", False)

    conveyor = airport.get_conveyor("JCT-01", "SORT-A")

    print(
        f"JCT-01 -> SORT-A available: "
        f"{conveyor.available}"
    )

    print("\nNetwork initialized successfully.")


if __name__ == "__main__":
    main()
