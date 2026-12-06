class HashNode:

    def __init__(self, key, value):
        self.key = key
        self.value = value
        self.next = None


class HashTable:

    INITIAL_CAPACITY = 16
    MAX_LOAD_FACTOR = 0.75

    def __init__(self, capacity=INITIAL_CAPACITY):
        self.capacity = max(1, capacity)
        self.buckets = [None] * self.capacity
        self._size = 0
        self.collisions = 0  # inserts that landed in a non-empty bucket

    def _hash(self, key):

        value = 5381

        for char in str(key):
            value = (value * 33 + ord(char)) & 0xFFFFFFFF

        return value % self.capacity

    def put(self, key, value):

        index = self._hash(key)
        node = self.buckets[index]

        while node is not None:
            if node.key == key:
                node.value = value
                return
            node = node.next

        new_node = HashNode(key, value)

        if self.buckets[index] is not None:
            self.collisions += 1

        new_node.next = self.buckets[index]
        self.buckets[index] = new_node
        self._size += 1

        if self._size / self.capacity > self.MAX_LOAD_FACTOR:
            self._resize(self.capacity * 2)

    def get(self, key, default=None):

        node = self.buckets[self._hash(key)]

        while node is not None:
            if node.key == key:
                return node.value
            node = node.next

        return default

    def contains(self, key):
        node = self.buckets[self._hash(key)]

        while node is not None:
            if node.key == key:
                return True
            node = node.next

        return False

    def remove(self, key, default=None):

        index = self._hash(key)
        node = self.buckets[index]
        previous = None

        while node is not None:
            if node.key == key:
                if previous is None:
                    self.buckets[index] = node.next
                else:
                    previous.next = node.next

                self._size -= 1
                return node.value

            previous = node
            node = node.next

        return default

    def _resize(self, new_capacity):

        old_buckets = self.buckets

        self.capacity = new_capacity
        self.buckets = [None] * new_capacity
        self._size = 0
        self.collisions = 0

        for head in old_buckets:
            node = head

            while node is not None:
                next_node = node.next
                self.put(node.key, node.value)
                node = next_node

    def keys(self):
        return [key for key, _ in self.items()]

    def values(self):
        return [value for _, value in self.items()]

    def items(self):
        result = []

        for head in self.buckets:
            node = head

            while node is not None:
                result.append((node.key, node.value))
                node = node.next

        return result

    def load_factor(self):
        return self._size / self.capacity

    def __len__(self):
        return self._size

    def __contains__(self, key):
        return self.contains(key)