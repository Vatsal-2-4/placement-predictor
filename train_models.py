"""Train the placement classifier and sample salary estimator."""
from __future__ import annotations

import json
import hashlib
from pathlib import Path

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from backend.app.modeling import MODEL_INPUT_COLUMNS, build_placement_pipeline

ROOT = Path(__file__).resolve().parent
PLACEMENT_DATA = ROOT / "data" / "student_placement"
TRAIN_DATA = PLACEMENT_DATA / "train.csv"
TEST_DATA = PLACEMENT_DATA / "test.csv"
LEGACY_DATA = ROOT / "data" / "placement_data.csv"
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)

TARGET_MAP = {"Not Placed": 0, "Placed": 1}
SALARY_FEATURES = [
    "department", "cgpa", "tenth_pct", "twelfth_pct", "backlogs", "internships",
    "projects", "certifications", "aptitude_score", "communication_score",
    "technical_score", "python", "java", "sql", "ml", "web_development", "cloud",
    "data_analytics",
]


def load_labeled_data(path: Path) -> tuple[pd.DataFrame, pd.Series]:
    frame = pd.read_csv(path)
    if "Placement_Status" not in frame:
        raise ValueError(f"{path} must contain Placement_Status labels.")
    if frame["Placement_Status"].isna().any():
        raise ValueError(f"{path} contains missing placement labels.")
    unknown_labels = set(frame["Placement_Status"].unique()) - TARGET_MAP.keys()
    if unknown_labels:
        raise ValueError(f"Unsupported Placement_Status values: {sorted(unknown_labels)}")
    missing_columns = set(MODEL_INPUT_COLUMNS) - set(frame.columns)
    if missing_columns:
        raise ValueError(f"{path} is missing model columns: {sorted(missing_columns)}")
    return frame[MODEL_INPUT_COLUMNS], frame["Placement_Status"].map(TARGET_MAP).astype(int)


def calibration_metrics(labels, probabilities, training_rate):
    bins = []
    for lower in range(10):
        mask = (probabilities >= lower / 10) & (
            (probabilities <= 1) if lower == 9 else (probabilities < (lower + 1) / 10)
        )
        if mask.any():
            bins.append({
                "lower": lower * 10,
                "upper": (lower + 1) * 10,
                "count": int(mask.sum()),
                "predicted": float(probabilities[mask].mean() * 100),
                "observed": float(labels[mask].mean() * 100),
            })
    return {
        "brier": float(brier_score_loss(labels, probabilities)),
        "baseline_brier": float(brier_score_loss(labels, [training_rate] * len(labels))),
        "bins": bins,
    }


def compare_placement_models(train_x, train_y, test_x, test_y, xgboost_model):
    logistic = build_placement_pipeline().set_params(
        model=LogisticRegression(max_iter=3000, random_state=42)
    ).fit(train_x, train_y)
    comparison = {}
    for name, model in (("XGBoost", xgboost_model), ("Logistic regression", logistic)):
        probabilities = model.predict_proba(test_x)[:, 1]
        tn, fp, fn, tp = confusion_matrix(test_y, probabilities >= 0.5, labels=[0, 1]).ravel()
        comparison[name] = {
            "roc_auc": float(roc_auc_score(test_y, probabilities)),
            "calibration": calibration_metrics(test_y, probabilities, float(train_y.mean())),
            "false_positives": int(fp),
            "false_negatives": int(fn),
            "error_rate": float((fp + fn) / (tn + fp + fn + tp)),
        }
    return comparison


def make_salary_preprocessor() -> ColumnTransformer:
    return ColumnTransformer(
        [
            ("cat", OneHotEncoder(handle_unknown="ignore"), ["department"]),
            (
                "num",
                Pipeline([("imputer", SimpleImputer(strategy="median")), ("scale", StandardScaler())]),
                [column for column in SALARY_FEATURES if column != "department"],
            ),
        ]
    )


train_x, train_y = load_labeled_data(TRAIN_DATA)
test_x, test_y = load_labeled_data(TEST_DATA)
train_source = pd.read_csv(TRAIN_DATA)
test_source = pd.read_csv(TEST_DATA)
if "Student_ID" in train_source and "Student_ID" in test_source:
    if set(train_source.Student_ID).intersection(test_source.Student_ID):
        raise ValueError("Student_ID values overlap between train.csv and test.csv.")

x_fit, x_valid, y_fit, y_valid = train_test_split(
    train_x, train_y, test_size=0.2, random_state=42, stratify=train_y
)
validation_model = build_placement_pipeline().fit(x_fit, y_fit)
validation_probabilities = validation_model.predict_proba(x_valid)[:, 1]
validation_roc_auc = float(roc_auc_score(y_valid, validation_probabilities))
baseline = build_placement_pipeline().set_params(
    model=LogisticRegression(max_iter=3000, random_state=42)
).fit(x_fit, y_fit)
baseline_roc_auc = float(roc_auc_score(y_valid, baseline.predict_proba(x_valid)[:, 1]))

# Fit the deployed artifact on all training rows; keep test.csv held out for evaluation.
placement_model = build_placement_pipeline().fit(train_x, train_y)
test_predictions = placement_model.predict(test_x)
test_probabilities = placement_model.predict_proba(test_x)[:, 1]

legacy = pd.read_csv(LEGACY_DATA)
placed = legacy[legacy.placed == 1]
salary_train, salary_test, salary_y_train, salary_y_test = train_test_split(
    placed[SALARY_FEATURES], placed["salary_lpa"], test_size=0.2, random_state=42
)
salary_model = Pipeline(
    [("preprocess", make_salary_preprocessor()), ("model", Ridge(alpha=2.0))]
).fit(salary_train, salary_y_train)
salary_predictions = salary_model.predict(salary_test)

metrics = {
    "placement_model": "XGBoost",
    "dataset_type": "Student Placement Dataset (supplied archive)",
    "records": int(len(train_x)),
    "test_records": int(len(test_x)),
    "placement_share": float(train_y.mean()),
    "accuracy": float(accuracy_score(test_y, test_predictions)),
    "balanced_accuracy": float(balanced_accuracy_score(test_y, test_predictions)),
    "precision": float(precision_score(test_y, test_predictions, zero_division=0)),
    "recall": float(recall_score(test_y, test_predictions, zero_division=0)),
    "f1": float(f1_score(test_y, test_predictions, zero_division=0)),
    "roc_auc": float(roc_auc_score(test_y, test_probabilities)),
    "calibration": calibration_metrics(test_y, test_probabilities, float(train_y.mean())),
    "model_comparison": compare_placement_models(train_x, train_y, test_x, test_y, placement_model),
    "confusion_matrix": confusion_matrix(test_y, test_predictions, labels=[0, 1]).tolist(),
    "validation_roc_auc": {
        "XGBoost (training holdout)": validation_roc_auc,
        "Logistic Regression (training holdout)": baseline_roc_auc,
    },
    "dataset_sha256": {
        "placement_train": hashlib.sha256(TRAIN_DATA.read_bytes()).hexdigest(),
        "placement_test": hashlib.sha256(TEST_DATA.read_bytes()).hexdigest(),
        "salary": hashlib.sha256(LEGACY_DATA.read_bytes()).hexdigest(),
    },
    "salary_dataset_type": "Synthetic demonstration cohort",
    "salary_mae_lpa": float(mean_absolute_error(salary_y_test, salary_predictions)),
    "salary_r2": float(r2_score(salary_y_test, salary_predictions)),
}

joblib.dump(placement_model, MODELS / "placement_model.joblib")
joblib.dump(salary_model, MODELS / "salary_model.joblib")
(MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
(MODELS / "feature_info.json").write_text(
    json.dumps(
        {
            "raw_features": MODEL_INPUT_COLUMNS,
            "categorical": ["Gender", "Degree", "Branch"],
            "engineered": ["Academic_Strength", "Experience_Score", "Skill_Power", "Risk_Score"],
            "excluded": ["Student_ID", "Age", "Certifications"],
        },
        indent=2,
    ),
    encoding="utf-8",
)
print(json.dumps(metrics, indent=2))
