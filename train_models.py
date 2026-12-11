"""Train and evaluate Placify AI demonstration models."""
from pathlib import Path
import json
import subprocess
import sys
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix, mean_absolute_error,
                             r2_score, roc_auc_score, balanced_accuracy_score)

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "placement_data.csv"
MODELS = ROOT / "models"
MODELS.mkdir(exist_ok=True)
if not DATA.exists():
    subprocess.run([sys.executable, str(ROOT / "generate_dataset.py")], cwd=ROOT, check=True)
df = pd.read_csv(DATA)
FEATURES = ["department", "cgpa", "tenth_pct", "twelfth_pct", "backlogs",
            "internships", "projects", "certifications", "aptitude_score",
            "communication_score", "technical_score", "python", "java", "sql",
            "ml", "web_development", "cloud", "data_analytics"]
CAT = ["department"]
NUM = [c for c in FEATURES if c not in CAT]

def make_preprocessor():
    return ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
        ("num", Pipeline([("imputer", SimpleImputer(strategy="median")),
                           ("scale", StandardScaler())]), NUM),
    ])

X, y = df[FEATURES], df["placed"]
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=.20, random_state=42, stratify=y)
classifier = Pipeline([("preprocess", make_preprocessor()),
                       ("model", LogisticRegression(max_iter=3000, class_weight="balanced"))])
classifier.fit(X_train, y_train)
pred = classifier.predict(X_test)
proba = classifier.predict_proba(X_test)[:, 1]
metrics = {
    "dataset_type": "synthetic demonstration data",
    "records": int(len(df)),
    "placement_share": float(y.mean()),
    "accuracy": float(accuracy_score(y_test, pred)),
    "balanced_accuracy": float(balanced_accuracy_score(y_test, pred)),
    "precision": float(precision_score(y_test, pred, zero_division=0)),
    "recall": float(recall_score(y_test, pred, zero_division=0)),
    "f1": float(f1_score(y_test, pred, zero_division=0)),
    "roc_auc": float(roc_auc_score(y_test, proba)),
    "confusion_matrix": confusion_matrix(y_test, pred, labels=[0, 1]).tolist(),
    "salary_mae_lpa": None,
    "salary_r2": None,
}
joblib.dump(classifier, MODELS / "placement_model.joblib")

placed = df[df.placed == 1]
Xs, ys = placed[FEATURES], placed["salary_lpa"]
Xs_train, Xs_test, ys_train, ys_test = train_test_split(
    Xs, ys, test_size=.20, random_state=42)
salary_model = Pipeline([("preprocess", make_preprocessor()), ("model", Ridge(alpha=2.0))])
salary_model.fit(Xs_train, ys_train)
salary_pred = salary_model.predict(Xs_test)
metrics["salary_mae_lpa"] = float(mean_absolute_error(ys_test, salary_pred))
metrics["salary_r2"] = float(r2_score(ys_test, salary_pred))
joblib.dump(salary_model, MODELS / "salary_model.joblib")
(MODELS / "metrics.json").write_text(json.dumps(metrics, indent=2))
(MODELS / "feature_info.json").write_text(json.dumps({"features": FEATURES, "categorical": CAT, "numerical": NUM}, indent=2))
print(json.dumps(metrics, indent=2))
