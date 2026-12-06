from core.baggage import Baggage
from core.hash_table import HashTable


class BaggageManager:
    def __init__(self):
        self.bags = HashTable()

    def register_bag(self, bag: Baggage):
        if self.bags.contains(bag.bag_id):
            raise ValueError(f"Duplicate baggage ID: {bag.bag_id}")

        self.bags.put(bag.bag_id, bag)

    def get_bag(self, bag_id: str):
        return self.bags.get(bag_id)

    def remove_bag(self, bag_id: str):
        return self.bags.remove(bag_id)

    def get_all_bags(self):
        return self.bags.values()

    def count(self):
        return len(self.bags)

    def get_bags_by_status(self, status):
        return [
            bag for bag in self.bags.values()
            if bag.status == status
        ]