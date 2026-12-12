import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from backend.app.evaluation import calibration_metrics
from backend.app.modeling import MODEL_INPUT_COLUMNS
from validate_later_batch import error_counts, evaluate


class EvaluationTests(unittest.TestCase):
    def test_calibration_includes_boundary_scores_once(self):
        result = calibration_metrics(
            pd.Series([0, 0, 1, 1]), np.array([0.0, 0.1, 0.9, 1.0]), 0.5,
        )
        self.assertEqual([entry["count"] for entry in result["bins"]], [1, 1, 2])
        self.assertAlmostEqual(result["brier"], 0.005)
        self.assertEqual(result["baseline_brier"], 0.25)

    def test_group_rates_require_each_outcome_denominator(self):
        result = error_counts(np.array([0] * 30 + [1] * 2), np.array([0.5] * 32))
        self.assertEqual(result["false_positive_rate"], 1.0)
        self.assertIsNone(result["false_negative_rate"])

    def test_rejects_overlap_with_original_data(self):
        training = pd.read_csv("data/student_placement/train.csv", dtype={"Student_ID": str})
        row = training.iloc[0]
        payload = {name: row[name] for name in MODEL_INPUT_COLUMNS}
        payload.update(Student_ID=row.Student_ID, Cohort="later", Placement_Status="Placed",
                       Technical_Quiz_Percent=70, Communication_Quiz_Percent=80)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cohort.csv"
            pd.DataFrame([payload]).to_csv(path, index=False)
            with self.assertRaisesRegex(ValueError, "overlap"):
                evaluate(path)
