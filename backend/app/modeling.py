from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import FunctionTransformer, Pipeline
from sklearn.preprocessing import OneHotEncoder
from xgboost import XGBClassifier

MODEL_INPUT_COLUMNS = [
    "Gender",
    "Degree",
    "Branch",
    "CGPA",
    "Internships",
    "Projects",
    "Coding_Skills",
    "Communication_Skills",
    "Aptitude_Test_Score",
    "Soft_Skills_Rating",
    "Backlogs",
]
CATEGORICAL_FEATURES = ["Gender", "Degree", "Branch"]
ENGINEERED_FEATURES = [
    "Academic_Strength",
    "Experience_Score",
    "Skill_Power",
    "Risk_Score",
]


def prepare_model_features(rows: pd.DataFrame) -> pd.DataFrame:
    rows = rows.copy()
    cgpa = pd.to_numeric(rows["CGPA"])
    rows["Academic_Strength"] = cgpa * pd.to_numeric(rows["Aptitude_Test_Score"]) / 100
    rows["Experience_Score"] = pd.to_numeric(rows["Internships"]) * 2 + pd.to_numeric(rows["Projects"])
    rows["Skill_Power"] = (
        pd.to_numeric(rows["Coding_Skills"])
        + pd.to_numeric(rows["Communication_Skills"])
        + pd.to_numeric(rows["Soft_Skills_Rating"])
    ) / 3
    rows["Risk_Score"] = pd.to_numeric(rows["Backlogs"]) / (cgpa + 0.1)
    return rows[CATEGORICAL_FEATURES + ENGINEERED_FEATURES]


def build_placement_pipeline(*, include_gender: bool = True) -> Pipeline:
    categories = CATEGORICAL_FEATURES if include_gender else [column for column in CATEGORICAL_FEATURES if column != "Gender"]
    preprocess = ColumnTransformer(
        [
            ("categorical", OneHotEncoder(handle_unknown="ignore", sparse_output=False), categories),
            ("numeric", "passthrough", ENGINEERED_FEATURES),
        ],
        verbose_feature_names_out=False,
    )
    return Pipeline(
        [
            ("features", FunctionTransformer(prepare_model_features, validate=False)),
            ("preprocess", preprocess),
            (
                "model",
                XGBClassifier(
                    n_estimators=500,
                    learning_rate=0.03,
                    max_depth=7,
                    subsample=0.9,
                    colsample_bytree=0.9,
                    reg_alpha=0.5,
                    reg_lambda=1,
                    objective="binary:logistic",
                    eval_metric="logloss",
                    random_state=42,
                    n_jobs=2,
                ),
            ),
        ]
    )
