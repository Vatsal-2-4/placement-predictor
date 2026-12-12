from sklearn.metrics import brier_score_loss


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
