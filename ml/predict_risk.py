"""Estimate pull request failure risk from changed files and model features."""
import os
import subprocess
import sys
from collections import Counter

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]


def diff_features(base):
    output = subprocess.run(
        ["git", "diff", "--numstat", f"{base}...HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout
    files_changed = 0
    lines_changed = 0
    deps_updated = 0
    test_paths = 0
    for row in output.splitlines():
        added, deleted, path = row.split("\t", 2)
        files_changed += 1
        if added.isdigit():
            lines_changed += int(added) + (int(deleted) if deleted.isdigit() else 0)
        if path == "requirements.txt" and added.isdigit():
            deps_updated += int(added)
        if path.startswith("tests/"):
            test_paths += 1
    author = subprocess.run(
        ["git", "log", "-1", "--format=%an", "HEAD"],
        capture_output=True, text=True, check=True,
    ).stdout.strip()
    recent_authors = subprocess.run(
        ["git", "log", "--since=30.days", "-n", "100", "--format=%an"],
        capture_output=True, text=True, check=True,
    ).stdout.splitlines()
    author_commits = Counter(recent_authors).get(author, 0)
    return {"files_changed": files_changed, "lines_changed": lines_changed,
            "deps_updated": deps_updated,
            "test_duration_trend": test_paths / max(files_changed, 1),
            "author_recent_commits": author_commits}


def main(base="origin/main"):
    features = diff_features(base)
    model = joblib.load("ml/model.joblib")
    probability = float(model.predict_proba(pd.DataFrame([features])[FEATURES])[0][1])
    level = "LOW" if probability < 0.30 else "MEDIUM" if probability < 0.60 else "HIGH"
    reasons = sorted(((name, float(value * coef)) for name, value, coef in
                      zip(FEATURES, features.values(), model.coef_[0]
                          if hasattr(model, "coef_") else model.feature_importances_)),
                     key=lambda pair: pair[1], reverse=True)[:2]
    reason_lines = "\n".join(f"- {name.replace('_', ' ').title()}: {value:.3f}"
                             for name, value in reasons)
    report = (f"## Build risk: {level} ({probability:.3f})\n\n"
              "Top contributing signals:\n" + reason_lines + "\n")
    print(f"Build risk: {level} ({probability:.3f})")
    print(reason_lines)
    with open("risk_comment.md", "w", encoding="utf-8") as out:
        out.write(report)
    with open("risk_level.txt", "w", encoding="utf-8") as out:
        out.write(level + "\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as out:
            out.write(f"level={level}\n")
    return level


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "origin/main")
