
from core.baggage import Baggage, BaggageStatus
from core.baggage_manager import BaggageManager

manager = BaggageManager()

# Register three bags
for i in range(1, 4):
    bag = Baggage(
        bag_id=f"BAG-{i:03}",
        flight_id="TK-1923",
        destination="MAKE-01"
    )
    manager.register_bag(bag)

# Retrieve a bag
bag = manager.get_bag("BAG-002")
print("Retrieved:", bag)

# Update status
bag.status = BaggageStatus.IN_TRANSIT

# Display statistics
print("Total bags:", manager.count())
print(
    "In transit:",
    len(manager.get_bags_by_status(BaggageStatus.IN_TRANSIT))
)

# Test duplicate ID protection
try:
    manager.register_bag(bag)
except ValueError as error:
    print("Duplicate protection:", error)
