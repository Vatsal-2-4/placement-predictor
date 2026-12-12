"""Evaluate frozen Placify model configurations on one authorized later cohort."""

import argparse
import hashlib
import json
from pathlib import Path

import joblib
import pandas as pd
from sklearn.metrics import confusion_matrix, roc_auc_score

from backend.app.evaluation import calibration_metrics
from backend.app.modeling import MODEL_INPUT_COLUMNS, build_placement_pipeline


ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "student_placement"
MODELS = ROOT / "models"
OUTCOMES = {"Not Placed": 0, "Placed": 1}
QUIZ_FIELDS = {
    "Technical_Quiz_Percent": "Coding_Skills",
    "Communication_Quiz_Percent": "Communication_Skills",
}


def error_counts(labels, probabilities) -> dict:
    tn, fp, fn, tp = confusion_matrix(labels, probabilities >= 0.5, labels=[0, 1]).ravel()
    negatives, positives = int(tn + fp), int(tp + fn)
    return {
        "records": negatives + positives,
        "actual_not_placed": negatives,
        "actual_placed": positives,
        "false_positives": int(fp),
        "false_negatives": int(fn),
        "false_positive_rate": float(fp / negatives) if negatives >= 30 else None,
        "false_negative_rate": float(fn / positives) if positives >= 30 else None,
    }


def evaluate(path: Path) -> dict:
    text_fields = ("Student_ID", "Cohort", "Gender", "Degree", "Branch")
    cohort = pd.read_csv(path, dtype=dict.fromkeys(text_fields, str))
    required = (set(MODEL_INPUT_COLUMNS) - set(QUIZ_FIELDS.values())) | set(QUIZ_FIELDS) | {
        "Student_ID", "Cohort", "Placement_Status",
    }
    missing = required - set(cohort.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if cohort.empty or cohort[list(required)].isna().any().any():
        raise ValueError("Provide at least one complete row with all required fields.")
    for field in text_fields:
        cohort[field] = cohort[field].str.strip()
        if cohort[field].eq("").any():
            raise ValueError(f"{field} contains blank values.")
    if cohort["Student_ID"].duplicated().any() or cohort["Cohort"].nunique() != 1:
        raise ValueError("Provide one cohort with one row per student.")
    for filename in ("train.csv", "test.csv"):
        earlier = pd.read_csv(DATA / filename, usecols=["Student_ID"], dtype=str)
        if set(cohort["Student_ID"]) & set(earlier["Student_ID"].str.strip()):
            raise ValueError(f"Student IDs overlap with the supplied {filename}.")

    labels = cohort["Placement_Status"].map(OUTCOMES)
    if labels.isna().any() or labels.nunique() != 2:
        raise ValueError("Use Placed and Not Placed outcomes and include both outcomes.")
    for quiz, feature in QUIZ_FIELDS.items():
        scores = pd.to_numeric(cohort[quiz], errors="coerce")
        if not scores.between(0, 100).all():
            raise ValueError(f"{quiz} must contain percentages from 0 to 100.")
        cohort[feature] = (scores / 10).round().clip(1, 10).astype(int)
    for field in set(MODEL_INPUT_COLUMNS) - {"Gender", "Degree", "Branch"}:
        values = pd.to_numeric(cohort[field], errors="coerce")
        if values.isna().any() or values.isin([float("inf"), float("-inf")]).any():
            raise ValueError(f"{field} must contain finite numbers.")
        cohort[field] = values

    metrics = json.loads((MODELS / "metrics.json").read_text(encoding="utf-8"))
    train_path = DATA / "train.csv"
    train_hash = hashlib.sha256(train_path.read_bytes()).hexdigest()
    if metrics.get("dataset_sha256", {}).get("placement_train") != train_hash:
        raise ValueError("The training CSV does not match the current model's recorded provenance.")
    training = pd.read_csv(train_path)
    training_labels = training["Placement_Status"].map(OUTCOMES)
    current = joblib.load(MODELS / "placement_model.joblib")
    candidate = build_placement_pipeline(include_gender=False).fit(training[MODEL_INPUT_COLUMNS], training_labels)
    results = {}
    for name, model in (("current", current), ("without_gender", candidate)):
        probabilities = model.predict_proba(cohort[MODEL_INPUT_COLUMNS])[:, 1]
        results[name] = {
            "roc_auc": float(roc_auc_score(labels, probabilities)),
            "calibration": calibration_metrics(labels, probabilities, float(training_labels.mean())),
            "errors": error_counts(labels, probabilities),
            "by_gender": {
                gender: error_counts(labels[group], probabilities[group.to_numpy()])
                for gender in sorted(cohort["Gender"].unique())
                for group in [cohort["Gender"].eq(gender)]
            },
        }
    return {
        "cohort": cohort["Cohort"].iloc[0],
        "records": len(cohort),
        "placement_rate": float(labels.mean()),
        "training_sha256": train_hash,
        "models": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort_csv", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new report path.")
    try:
        report = evaluate(args.cohort_csv)
        with args.output.open("x", encoding="utf-8") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Later-batch validation failed: {exc}\n")
    print(f"Wrote aggregate results for {report['records']} records to {args.output}.")


if __name__ == "__main__":
    main()
