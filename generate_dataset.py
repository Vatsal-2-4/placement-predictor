"""Generate a reproducible synthetic placement dataset for Placify AI demos.

This data is artificial and must never be represented as real institutional data.
"""
import numpy as np
import pandas as pd
from pathlib import Path

SEED = 42
N = 1600
rng = np.random.default_rng(SEED)

DEPARTMENTS = ["AIML", "CSE", "ISE", "ECE", "EEE", "ME"]
df = pd.DataFrame({
    "student_id": [f"STU{i:04d}" for i in range(1, N + 1)],
    "year": rng.choice([2023, 2024, 2025, 2026], N, p=[.15, .23, .31, .31]),
    "department": rng.choice(DEPARTMENTS, N, p=[.22, .22, .18, .16, .10, .12]),
    "cgpa": np.clip(rng.normal(7.65, .82, N), 5, 10).round(2),
    "tenth_pct": np.clip(rng.normal(78, 9.5, N), 45, 100).round(1),
    "twelfth_pct": np.clip(rng.normal(76, 10.5, N), 45, 100).round(1),
    "backlogs": np.clip(rng.poisson(.65, N), 0, 5),
    "internships": np.clip(rng.poisson(1.25, N), 0, 4),
    "projects": np.clip(rng.poisson(2.3, N), 0, 7),
    "certifications": np.clip(rng.poisson(1.7, N), 0, 7),
    "aptitude_score": np.clip(rng.normal(69, 13, N), 25, 100).round(1),
    "communication_score": np.clip(rng.normal(71, 12, N), 25, 100).round(1),
    "technical_score": np.clip(rng.normal(70, 14, N), 25, 100).round(1),
})

skill_base = {"python": .48, "java": .42, "sql": .52, "ml": .30,
              "web_development": .38, "cloud": .28, "data_analytics": .35}
for skill, base in skill_base.items():
    chance = np.clip(base + .32 * (df.technical_score - 50) / 100, .05, .92)
    df[skill] = (rng.random(N) < chance).astype(int)

# Positive, monotonic feature contributions; intercept is calibrated to a
# plausible demo placement prevalence rather than producing an almost-all-positive target.
raw = (
    .72 * (df.cgpa - 7.0) + .018 * (df.tenth_pct - 75) + .020 * (df.twelfth_pct - 75)
    - .55 * df.backlogs + .34 * df.internships + .20 * df.projects
    + .12 * df.certifications + .018 * (df.aptitude_score - 65)
    + .019 * (df.communication_score - 65) + .025 * (df.technical_score - 65)
    + .45 * df.python + .20 * df.java + .42 * df.sql + .38 * df.ml
    + .20 * df.web_development + .35 * df.cloud + .38 * df.data_analytics
)
# Solve for intercept so expected probability is approximately 68%.
lo, hi = -12.0, 8.0
for _ in range(100):
    mid = (lo + hi) / 2
    mean_prob = (1 / (1 + np.exp(-(raw + mid)))).mean()
    if mean_prob < .68:
        lo = mid
    else:
        hi = mid
prob = 1 / (1 + np.exp(-(raw + (lo + hi) / 2)))
df["placed"] = (rng.random(N) < prob).astype(int)

salary = (
    1.2 + .52 * df.cgpa + .020 * df.technical_score + .30 * df.internships
    + .18 * df.projects + .10 * df.certifications + .45 * df.python
    + .25 * df.sql + .55 * df.ml + .35 * df.cloud + .25 * df.data_analytics
    + rng.normal(0, .75, N)
)
df["salary_lpa"] = np.where(df.placed == 1, np.clip(salary, 2.5, 24).round(2), 0)
companies = []
for row in df.itertuples():
    if not row.placed:
        companies.append("Not Placed")
    elif row.salary_lpa >= 12:
        companies.append(rng.choice(["Amazon", "Microsoft", "Deloitte"]))
    elif row.salary_lpa >= 7:
        companies.append(rng.choice(["Accenture", "Capgemini", "TCS", "Deloitte"]))
    else:
        companies.append(rng.choice(["TCS", "Infosys", "Wipro", "Other"]))
df["company"] = companies

out = Path("data/placement_data.csv")
out.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(out, index=False)
print(f"Created {N} synthetic records; placement share={df.placed.mean():.1%}")
