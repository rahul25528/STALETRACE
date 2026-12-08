from copy import deepcopy
from threading import Lock


class Node:

    def __init__(self, key=None, value=None):
        self.key = key
        self.value = value
        self.prev = None
        self.next = None


class LRUCache:

    def __init__(self, capacity=3):

        if capacity <= 0:
            raise ValueError("Capacity must be positive")

        self.capacity = capacity
        self.storage = {}

        self.hits = 0
        self.misses = 0
        self.evictions = 0

        # Thread synchronization
        self._lock = Lock()

        # Dummy nodes
        self.head = Node()
        self.tail = Node()

        self.head.next = self.tail
        self.tail.prev = self.head

    def _remove(self, node):

        node.prev.next = node.next
        node.next.prev = node.prev

    def _add_to_front(self, node):

        node.prev = self.head
        node.next = self.head.next

        self.head.next.prev = node
        self.head.next = node

    def get(self, key):

        with self._lock:

            if key not in self.storage:
                self.misses += 1
                return None

            self.hits += 1

            node = self.storage[key]

            self._remove(node)
            self._add_to_front(node)

            return deepcopy(node.value)

    def put(self, key, value):

        with self._lock:

            if key in self.storage:

                node = self.storage[key]
                node.value = deepcopy(value)

                self._remove(node)
                self._add_to_front(node)

                return

            node = Node(key, deepcopy(value))

            self.storage[key] = node
            self._add_to_front(node)

            if len(self.storage) > self.capacity:

                lru_node = self.tail.prev

                self._remove(lru_node)
                del self.storage[lru_node.key]

                self.evictions += 1

    def delete(self, key):

        with self._lock:

            if key in self.storage:

                node = self.storage.pop(key)
                self._remove(node)

    def clear(self):

        with self._lock:

            self.storage.clear()

            self.head.next = self.tail
            self.tail.prev = self.head

    def get_keys(self):

        with self._lock:

            keys = []
            current = self.head.next

            while current is not self.tail:

                keys.append(current.key)
                current = current.next

            return keys

    def get_stats(self):

        with self._lock:

            total = self.hits + self.misses

            return {
                "hits": self.hits,
                "misses": self.misses,
                "evictions": self.evictions,
                "size": len(self.storage),
                "capacity": self.capacity,
                "hit_rate": round(
                    self.hits / total * 100, 2
                ) if total else 0
            }