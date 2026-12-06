"""Compare current performance to baseline using configurable limits."""
import json
import os
import sys


def main():
    with open("perf/baseline.json", encoding="utf-8") as source:
        baseline = json.load(source)
    with open("perf/current.json", encoding="utf-8") as source:
        current = json.load(source)
    limits = {
        "p95_ms": float(os.getenv("P95_MAX_REGRESSION", "0.10")),
        "p99_ms": float(os.getenv("P99_MAX_REGRESSION", "0.20")),
        "peak_memory_bytes": float(os.getenv("PEAK_MEMORY_MAX_REGRESSION", "0.15")),
    }
    failures = []
    for metric, limit in limits.items():
        before, after = baseline[metric], current[metric]
        if before > 0 and after > before * (1 + limit):
            failures.append(f"{metric}: baseline={before:.3f}, current={after:.3f}, "
                            f"limit={limit:.0%}")
    if failures:
        print("Performance regression:\n" + "\n".join(failures))
        return 1
    print("Performance OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
