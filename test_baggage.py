from core.baggage import Baggage, BaggageStatus

bag = Baggage(
    bag_id="BAG-001",
    flight_id="TK-1923",
    destination="MAKE-01",
    priority=2
)

bag.current_node = "IND-A"

bag.set_route([
    "IND-A",
    "SCR-01",
    "JCT-01",
    "SORT-A",
    "JCT-03",
    "MAKE-01"
])

print(bag)
print("Next station:", bag.next_node())

bag.status = BaggageStatus.IN_TRANSIT
bag.move_to("SCR-01")

print("Current station:", bag.current_node)
print("Next station:", bag.next_node())
print("Status:", bag.status.value)
