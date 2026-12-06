"""Rank tests by adjacent result flips and quarantine the flakiest tests."""
import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)
flips = df.groupby("test")["fail"].apply(lambda values: values.diff().ne(0).iloc[1:].sum())
runs = df.groupby("test")["fail"].size()
rates = (flips / (runs - 1)).sort_values(ascending=False)
print("test flip_rate")
for test, rate in rates.items():
    print(f"{test} {rate:.3f}")
with open("quarantine.txt", "w", encoding="utf-8") as out:
    out.writelines(f"{test}\n" for test, rate in rates.items() if rate >= 0.20)
