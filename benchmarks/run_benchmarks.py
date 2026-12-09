import json
import math
import platform

from pathlib import Path
from statistics import mean, median
from tempfile import TemporaryDirectory
from time import perf_counter_ns

from backend.lru_cache import LRUCache
from backend.trace_store import TraceStore
from backend.replay_engine import ReplayEngine
from backend.minimizer import TraceMinimizer


BASE_DIR = Path(__file__).resolve().parent.parent

TRACE_DIR = BASE_DIR / "datasets" / "traces"

ORIGINAL_TRACE = TRACE_DIR / "stale_read.json"

MINIMIZED_TRACE = (
    TRACE_DIR / "minimized_stale_read.json"
)

REPORT_PATH = (
    BASE_DIR / "benchmarks" / "benchmark_results.json"
)


# ==========================================
# BENCHMARK CONFIGURATION
# ==========================================

CACHE_REQUESTS = 10000

CACHE_RUNS = 10

REPLAY_RUNS = 100

MINIMIZATION_RUNS = 20


# ==========================================
# PERFORMANCE UTILITIES
# ==========================================

def elapsed_ms(start_time):

    return (
        perf_counter_ns() - start_time
    ) / 1_000_000


def calculate_statistics(samples):

    if not samples:

        raise ValueError("No benchmark samples")

    ordered = sorted(samples)

    p95_index = math.ceil(
        0.95 * len(ordered)
    ) - 1

    return {
        "runs": len(samples),
        "min_ms": round(min(samples), 6),
        "max_ms": round(max(samples), 6),
        "mean_ms": round(mean(samples), 6),
        "median_ms": round(median(samples), 6),
        "p95_ms": round(ordered[p95_index], 6)
    }


# ==========================================
# BENCHMARK 1: CUSTOM LRU CACHE
# ==========================================

def benchmark_cache():

    print("\nBENCHMARK 1: CUSTOM LRU CACHE")

    capacity = 128

    hot_keys = 64

    timings = []

    throughputs = []

    total_hits = 0

    total_misses = 0

    total_evictions = 0

    for _ in range(CACHE_RUNS):

        cache = LRUCache(capacity=capacity)

        # Warm up frequently accessed products
        for key in range(hot_keys):

            cache.put(
                key,
                {
                    "product_id": key,
                    "price": 1000,
                    "version": 1
                }
            )

        # 90% hot-key requests
        # 10% unique cold-key requests
        workload = [
            hot_keys + index
            if index % 10 == 0
            else index % hot_keys

            for index in range(CACHE_REQUESTS)
        ]

        start = perf_counter_ns()

        for key in workload:

            product = cache.get(key)

            if product is None:

                cache.put(
                    key,
                    {
                        "product_id": key,
                        "price": 1000,
                        "version": 1
                    }
                )

        duration = elapsed_ms(start)

        timings.append(duration)

        throughputs.append(
            CACHE_REQUESTS / (duration / 1000)
        )

        stats = cache.get_stats()

        if stats["size"] > capacity:

            raise RuntimeError(
                "Cache capacity exceeded"
            )

        if (
            stats["hits"] + stats["misses"]
            != CACHE_REQUESTS
        ):

            raise RuntimeError(
                "Incorrect cache statistics"
            )

        total_hits += stats["hits"]

        total_misses += stats["misses"]

        total_evictions += stats["evictions"]

    total_requests = CACHE_REQUESTS * CACHE_RUNS

    return {
        "cache_capacity": capacity,
        "requests_per_run": CACHE_REQUESTS,
        "total_requests": total_requests,
        "hits": total_hits,
        "misses": total_misses,
        "evictions": total_evictions,
        "hit_rate_percent": round(
            total_hits / total_requests * 100, 2
        ),
        "mean_requests_per_second": round(
            mean(throughputs), 2
        ),
        "mean_ms_per_request": round(
            mean(timings) / CACHE_REQUESTS, 6
        ),
        "timing": calculate_statistics(timings)
    }


# ==========================================
# BENCHMARK 2: DETERMINISTIC REPLAY
# ==========================================

def replay_signature(result):

    return {
        "status": result["status"],
        "bug_report": result["bug_report"],
        "violation_count": result["violation_count"],
        "violations": result["violations"],
        "final_state": result["final_state"],
        "cache_stats": result["cache_stats"]
    }


def benchmark_replay(trace_path, trace_name):

    print(
        f"\nBENCHMARK: {trace_name.upper()} TRACE REPLAY"
    )

    trace = TraceStore.load_trace(trace_path)

    timings = []

    successful_runs = 0

    identical_runs = 0

    # Warm-up and establish reference result
    baseline = ReplayEngine().replay(trace)

    if baseline["status"] != "BUG_REPRODUCED":

        raise RuntimeError(
            "Reference trace does not reproduce a bug"
        )

    reference = replay_signature(baseline)

    for _ in range(REPLAY_RUNS):

        start = perf_counter_ns()

        result = ReplayEngine().replay(trace)

        timings.append(elapsed_ms(start))

        if result["status"] == "BUG_REPRODUCED":

            successful_runs += 1

        if replay_signature(result) == reference:

            identical_runs += 1

    return {
        "trace_name": trace_name,
        "event_count": len(trace["events"]),
        "total_runs": REPLAY_RUNS,
        "successful_reproductions": successful_runs,
        "identical_results": identical_runs,
        "reproduction_rate_percent": round(
            successful_runs / REPLAY_RUNS * 100, 2
        ),
        "determinism_rate_percent": round(
            identical_runs / REPLAY_RUNS * 100, 2
        ),
        "timing": calculate_statistics(timings)
    }


# ==========================================
# BENCHMARK 3: DELTA DEBUGGING
# ==========================================

def benchmark_minimization():

    print("\nBENCHMARK: DELTA DEBUGGING")

    timings = []

    reductions = []

    attempt_counts = []

    preserved_failures = 0

    one_minimal_runs = 0

    original_bytes = ORIGINAL_TRACE.read_bytes()

    original_trace = TraceStore.load_trace(
        ORIGINAL_TRACE
    )

    baseline = ReplayEngine().replay(
        original_trace
    )

    if baseline["status"] != "BUG_REPRODUCED":

        raise RuntimeError(
            "Original failure could not be reproduced"
        )

    expected_bug = baseline["bug_report"]

    # Temporary directory protects project datasets
    with TemporaryDirectory() as temp_dir:

        for index in range(MINIMIZATION_RUNS):

            output_path = (
                Path(temp_dir)
                / f"minimized_{index}.json"
            )

            start = perf_counter_ns()

            report = TraceMinimizer().minimize_trace(
                ORIGINAL_TRACE,
                output_path
            )

            timings.append(elapsed_ms(start))

            reductions.append(
                report["reduction_percent"]
            )

            attempt_counts.append(
                report["attempts"]
            )

            # Independently verify minimized failure
            minimized_trace = TraceStore.load_trace(
                output_path
            )

            result = ReplayEngine().replay(
                minimized_trace
            )

            if (
                report["failure_preserved"]
                and result["status"] == "BUG_REPRODUCED"
                and result["bug_report"] == expected_bug
            ):

                preserved_failures += 1

            if report["one_minimal"]:

                one_minimal_runs += 1

    if ORIGINAL_TRACE.read_bytes() != original_bytes:

        raise RuntimeError(
            "Original execution trace was modified"
        )

    return {
        "total_runs": MINIMIZATION_RUNS,
        "failure_preserved_runs": preserved_failures,
        "one_minimal_runs": one_minimal_runs,
        "failure_preservation_percent": round(
            preserved_failures
            / MINIMIZATION_RUNS * 100, 2
        ),
        "mean_reduction_percent": round(
            mean(reductions), 2
        ),
        "mean_attempts": round(
            mean(attempt_counts), 2
        ),
        "timing": calculate_statistics(timings)
    }


# ==========================================
# EXECUTE ALL BENCHMARKS
# ==========================================

def run_benchmarks():

    print("=" * 55)

    print("STALETRACE PERFORMANCE BENCHMARKS")

    print("=" * 55)

    cache_results = benchmark_cache()

    original_replay = benchmark_replay(
        ORIGINAL_TRACE,
        "original"
    )

    minimized_replay = benchmark_replay(
        MINIMIZED_TRACE,
        "minimized"
    )

    minimization_results = benchmark_minimization()

    report = {
        "project": "STALETRACE",
        "python_version": platform.python_version(),
        "operating_system": platform.platform(),
        "cache": cache_results,
        "original_replay": original_replay,
        "minimized_replay": minimized_replay,
        "delta_debugging": minimization_results
    }

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    REPORT_PATH.write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print("\n" + "=" * 55)

    print("BENCHMARK RESULTS")

    print("=" * 55)

    print(json.dumps(report, indent=4))

    print("\nReport saved to:")

    print(REPORT_PATH)

    return report


if __name__ == "__main__":

    run_benchmarks()