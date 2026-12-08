from copy import deepcopy


class Cache:

    def __init__(self):
        self.storage = {}
        self.hits = 0
        self.misses = 0

    def get(self, key):

        if key in self.storage:
            self.hits += 1
            return deepcopy(self.storage[key])

        self.misses += 1
        return None

    def put(self, key, value):
        self.storage[key] = deepcopy(value)

    def delete(self, key):
        self.storage.pop(key, None)

    def clear(self):
        self.storage.clear()

    def get_stats(self):

        total = self.hits + self.misses

        hit_rate = (
            self.hits / total * 100
            if total > 0 else 0
        )

        return {
            "hits": self.hits,
            "misses": self.misses,
            "size": len(self.storage),
            "hit_rate": round(hit_rate, 2)
        }