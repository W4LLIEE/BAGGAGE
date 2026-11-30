from core.baggage import Baggage


class BaggageManager:
    def __init__(self):
        self.bags: dict[str, Baggage] = {}

    def register_bag(self, bag: Baggage):
        if bag.bag_id in self.bags:
            raise ValueError(f"Duplicate baggage ID: {bag.bag_id}")

        self.bags[bag.bag_id] = bag

    def get_bag(self, bag_id: str):
        return self.bags.get(bag_id)

    def remove_bag(self, bag_id: str):
        return self.bags.pop(bag_id, None)

    def get_all_bags(self):
        return list(self.bags.values())

    def count(self):
        return len(self.bags)

    def get_bags_by_status(self, status):
        return [
            bag for bag in self.bags.values()
            if bag.status == status
        ]
