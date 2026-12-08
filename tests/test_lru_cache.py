import pytest

from backend.lru_cache import LRUCache


def test_lru_put_and_get():
    cache = LRUCache(capacity=2)

    cache.put(1, "Smartphone")

    assert cache.get(1) == "Smartphone"


def test_lru_cache_miss():
    cache = LRUCache(capacity=2)

    assert cache.get(99) is None


def test_lru_access_order():
    cache = LRUCache(capacity=3)

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")
    cache.put(3, "Headphones")

    cache.get(1)

    assert cache.get_keys() == [1, 3, 2]


def test_lru_eviction():
    cache = LRUCache(capacity=2)

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")

    cache.get(1)

    cache.put(3, "Headphones")

    assert cache.get(2) is None
    assert cache.get_keys() == [3, 1]
    assert cache.get_stats()["evictions"] == 1


def test_lru_update_existing_key():
    cache = LRUCache(capacity=2)

    cache.put(1, 50000)
    cache.put(2, 75000)

    cache.put(1, 40000)

    assert cache.get(1) == 40000
    assert cache.get_keys() == [1, 2]
    assert cache.get_stats()["size"] == 2
    assert cache.get_stats()["evictions"] == 0


def test_lru_delete():
    cache = LRUCache(capacity=2)

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")

    cache.delete(1)

    assert cache.get(1) is None
    assert cache.get_keys() == [2]


def test_lru_clear():
    cache = LRUCache(capacity=2)

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")

    cache.clear()

    assert cache.get_keys() == []
    assert cache.get_stats()["size"] == 0

    cache.put(3, "Headphones")

    assert cache.get(3) == "Headphones"


def test_lru_capacity_one():
    cache = LRUCache(capacity=1)

    cache.put(1, "Smartphone")
    cache.put(2, "Laptop")

    assert cache.get(1) is None
    assert cache.get(2) == "Laptop"
    assert cache.get_keys() == [2]


def test_lru_invalid_capacity():
    with pytest.raises(ValueError):
        LRUCache(capacity=0)


def test_lru_statistics():
    cache = LRUCache(capacity=2)

    requests = [1, 2, 1, 3, 2]

    for key in requests:
        if cache.get(key) is None:
            cache.put(key, key)

    stats = cache.get_stats()

    assert stats["hits"] == 1
    assert stats["misses"] == 4
    assert stats["evictions"] == 2
    assert stats["size"] == 2
    assert stats["capacity"] == 2
    assert stats["hit_rate"] == 20.0


def test_lru_data_isolation():
    cache = LRUCache(capacity=2)

    product = {
        "price": 50000,
        "version": 1
    }

    cache.put(1, product)

    product["price"] = 40000
    product["version"] = 2

    cached_product = cache.get(1)

    assert cached_product["price"] == 50000
    assert cached_product["version"] == 1

    cached_product["price"] = 30000

    assert cache.get(1)["price"] == 50000