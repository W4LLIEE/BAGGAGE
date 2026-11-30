
from core.min_heap import MinHeap


class BaggagePriorityQueue:
    def __init__(self):
        self.heap = MinHeap()
        self.counter = 0

    def enqueue(self, bag):
        self.heap.push((bag.priority, self.counter, bag))
        self.counter += 1

    def dequeue(self):
        if self.heap.is_empty():
            raise IndexError("Priority queue is empty")

        return self.heap.pop()[2]

    def peek(self):
        if self.heap.is_empty():
            raise IndexError("Priority queue is empty")

        return self.heap.peek()[2]

    def is_empty(self):
        return self.heap.is_empty()

    def size(self):
        return self.heap.size()
