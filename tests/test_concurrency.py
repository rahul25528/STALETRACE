from concurrent.futures import ThreadPoolExecutor

from backend.lru_cache import LRUCache


def test_concurrent_cache_operations():

    cache = LRUCache(capacity=10)

    def worker(worker_id):

        for i in range(100):

            key = worker_id * 100 + i

            cache.put(key, {
                "price": 50000,
                "version": 1
            })

            cache.get(key)

    with ThreadPoolExecutor(max_workers=5) as executor:

        list(executor.map(worker, range(5)))

    stats = cache.get_stats()
    keys = cache.get_keys()

    assert stats["size"] == 10
    assert len(keys) == 10
    assert len(set(keys)) == 10

    assert stats["hits"] + stats["misses"] == 500
    assert stats["evictions"] == 490


def test_concurrent_cache_hits():

    cache = LRUCache(capacity=2)

    cache.put(1, "Smartphone")

    def worker(_):

        for _ in range(100):

            assert cache.get(1) == "Smartphone"

    with ThreadPoolExecutor(max_workers=5) as executor:

        list(executor.map(worker, range(5)))

    stats = cache.get_stats()

    assert stats["hits"] == 500
    assert stats["misses"] == 0
    assert stats["size"] == 1
    assert cache.get_keys() == [1]