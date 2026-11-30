
class QueueNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class BaggageQueue:
    def __init__(self):
        self.front = None
        self.rear = None
        self._size = 0

    def enqueue(self, bag):
        new_node = QueueNode(bag)

        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node

        self._size += 1

    def dequeue(self):
        if self.front is None:
            raise IndexError("Cannot dequeue from empty queue")

        bag = self.front.data
        self.front = self.front.next

        if self.front is None:
            self.rear = None

        self._size -= 1
        return bag

    def peek(self):
        if self.front is None:
            raise IndexError("Queue is empty")

        return self.front.data

    def is_empty(self):
        return self.front is None

    def size(self):
        return self._size
