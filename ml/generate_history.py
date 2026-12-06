"""Generate reproducible synthetic build history and test rerun outcomes."""
import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
    "test_duration_trend": rng.normal(0.0, 1.0, n),
    "author_recent_commits": rng.poisson(4, n),
})
score = (
    0.04 * df["files_changed"]
    + 0.0015 * df["lines_changed"]
    + 0.25 * df["deps_updated"]
    + 0.35 * df["test_duration_trend"]
    - 0.08 * df["author_recent_commits"]
    - 3.2
    + rng.normal(0, 0.2, n)
)
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)

flaky_chances = {"test_orders": 0.0, "test_inventory": 0.0,
                 "test_checkout": 0.35, "test_payment": 0.42,
                 "test_shipping": 0.0}
runs = [
    {"test": test, "run": run,
     "result": "fail" if rng.random() < chance else "pass"}
    for test, chance in flaky_chances.items()
    for run in range(1, 21)
]
pd.DataFrame(runs).to_csv("ml/test_runs.csv", index=False)
