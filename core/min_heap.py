
class MinHeap:
    def __init__(self):
        self.heap = []

    def push(self, value):
        self.heap.append(value)
        current = len(self.heap) - 1

        while current > 0:
            parent = (current - 1) // 2

            if self.heap[current] < self.heap[parent]:
                self.heap[current], self.heap[parent] = (
                    self.heap[parent],
                    self.heap[current]
                )
                current = parent
            else:
                break

    def pop(self):
        if not self.heap:
            raise IndexError("Cannot pop from an empty heap")

        smallest = self.heap[0]
        last = self.heap.pop()

        if self.heap:
            self.heap[0] = last
            current = 0

            while True:
                left = 2 * current + 1
                right = 2 * current + 2
                smallest_child = current

                if (
                    left < len(self.heap)
                    and self.heap[left] < self.heap[smallest_child]
                ):
                    smallest_child = left

                if (
                    right < len(self.heap)
                    and self.heap[right] < self.heap[smallest_child]
                ):
                    smallest_child = right

                if smallest_child == current:
                    break

                self.heap[current], self.heap[smallest_child] = (
                    self.heap[smallest_child],
                    self.heap[current]
                )
                current = smallest_child

        return smallest

    def peek(self):
        if not self.heap:
            raise IndexError("Heap is empty")

        return self.heap[0]

    def is_empty(self):
        return len(self.heap) == 0

    def size(self):
        return len(self.heap)
