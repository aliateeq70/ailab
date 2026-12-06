"""Measure parser latency percentiles and peak allocation size."""
import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
ITERATIONS = 1000
WARMUP_ITERATIONS = 20


def measure():
    times = []
    for _ in range(WARMUP_ITERATIONS):
        parse_orders(SAMPLE)
    for _ in range(ITERATIONS):
        start = time.perf_counter_ns()
        parse_orders(SAMPLE)
        times.append((time.perf_counter_ns() - start) / 1_000_000)
    tracemalloc.start()
    parse_orders(SAMPLE)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    ordered = sorted(times)
    return {"p95_ms": ordered[int(0.95 * len(ordered)) - 1],
            "p99_ms": ordered[int(0.99 * len(ordered)) - 1],
            "peak_memory_bytes": peak}


if __name__ == "__main__":
    with open(sys.argv[1], "w", encoding="utf-8") as out:
        json.dump(measure(), out, indent=2)
        out.write("\n")
