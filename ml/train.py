"""Compare failure classifiers with and without the added lab features."""
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, precision_score, recall_score
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]
BASE_FEATURES = FEATURES[:3]
TARGET = "failed"


def make_models():
    return {
        "logistic regression": LogisticRegression(max_iter=5000),
        "random forest": RandomForestClassifier(
            n_estimators=200, min_samples_leaf=3, random_state=42
        ),
    }


def score_models(frame, features):
    x_train, x_test, y_train, y_test = train_test_split(
        frame[features], frame[TARGET], test_size=0.25,
        stratify=frame[TARGET], random_state=42,
    )
    fitted = {}
    metrics = {}
    for name, model in make_models().items():
        model.fit(x_train, y_train)
        prediction = model.predict(x_test)
        tn, fp, fn, tp = confusion_matrix(y_test, prediction, labels=[0, 1]).ravel()
        metrics[name] = {
            "precision": precision_score(y_test, prediction, zero_division=0),
            "recall": recall_score(y_test, prediction, zero_division=0),
            "false alarm rate": fp / (fp + tn) if fp + tn else 0.0,
        }
        fitted[name] = model
    return metrics, fitted


def main():
    frame = pd.read_csv("ml/build_history.csv")
    before, _ = score_models(frame, BASE_FEATURES)
    after, fitted = score_models(frame, FEATURES)
    for label, result in (("before", before), ("after", after)):
        print(label)
        for name, values in result.items():
            print(f"{name}: precision={values['precision']:.3f}, "
                  f"recall={values['recall']:.3f}, "
                  f"false alarm rate={values['false alarm rate']:.3f}")

    def quality(values):
        return values["recall"] + values["precision"] - values["false alarm rate"]

    winners = {name: fitted[name] for name in fitted}
    chosen = max(after, key=lambda name: quality(after[name]))
    joblib.dump(winners[chosen], "ml/model.joblib")
    joblib.dump(make_models()["logistic regression"], "ml/model_before.joblib")
    # Retain the actual trained pre-feature baseline for reproducible comparison.
    _, before_fitted = score_models(frame, BASE_FEATURES)
    joblib.dump(before_fitted["logistic regression"], "ml/model_before.joblib")
    rows = ["| Feature set | Model | Precision | Recall | False alarm rate |",
            "|---|---|---:|---:|---:|"]
    for feature_set, result in (("Before", before), ("After", after)):
        for name, values in result.items():
            rows.append(f"| {feature_set} | {name.title()} | "
                        f"{values['precision']:.3f} | {values['recall']:.3f} | "
                        f"{values['false alarm rate']:.3f} |")
    rows += ["", f"Saved model choice: {chosen.title()}, selected by highest "
             "precision + recall - false alarm rate on the fixed held-out split."]
    with open("ml/metrics.md", "w", encoding="utf-8") as out:
        out.write("\n".join(rows) + "\n")


if __name__ == "__main__":
    main()
