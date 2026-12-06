import unittest

from core.hash_table import HashTable


class HashTableTests(unittest.TestCase):
    def test_put_get_and_overwrite(self):
        table = HashTable()
        table.put("BAG-00001", "a")
        table.put("BAG-00002", "b")
        table.put("BAG-00001", "c")

        self.assertEqual(table.get("BAG-00001"), "c")
        self.assertEqual(table.get("BAG-00002"), "b")
        self.assertEqual(len(table), 2)

    def test_missing_key(self):
        table = HashTable()
        self.assertIsNone(table.get("nope"))
        self.assertEqual(table.get("nope", "default"), "default")
        self.assertFalse(table.contains("nope"))

    def test_remove(self):
        table = HashTable()
        table.put("x", 1)

        self.assertEqual(table.remove("x"), 1)
        self.assertIsNone(table.remove("x"))
        self.assertEqual(len(table), 0)

    def test_collisions_are_handled(self):
        table = HashTable(capacity=1)  # everything lands in one bucket
        table.MAX_LOAD_FACTOR = 1000   # stop it from resizing away the collisions

        for i in range(20):
            table.put(f"key-{i}", i)

        self.assertGreater(table.collisions, 0)

        for i in range(20):
            self.assertEqual(table.get(f"key-{i}"), i)

        table.remove("key-10")
        self.assertIsNone(table.get("key-10"))
        self.assertEqual(table.get("key-11"), 11)

    def test_resize_keeps_every_entry(self):
        table = HashTable()
        start_capacity = table.capacity

        for i in range(5000):
            table.put(f"BAG-{i:05}", i)

        self.assertGreater(table.capacity, start_capacity)
        self.assertLessEqual(table.load_factor(), table.MAX_LOAD_FACTOR)
        self.assertEqual(len(table), 5000)
        self.assertEqual(sorted(table.values()), list(range(5000)))

        for i in range(5000):
            self.assertEqual(table.get(f"BAG-{i:05}"), i)


if __name__ == "__main__":
    unittest.main()