# Placement model validation

The placement classifier is evaluated on the supplied `test.csv`. That file shares the schema of `train.csv`, and neither file identifies a graduation year or student batch. The reported metrics measure performance on the supplied split. They do not establish how the model performs on a later batch.

To validate on a later batch, collect authorized placement outcomes with a graduation year or cohort ID. Train and tune on earlier cohorts, then evaluate once on a later cohort held out from preprocessing, feature selection, and tuning. Check that student IDs do not overlap across splits. Report the cohort sizes, placement rates, and metrics for the later cohort separately from the supplied split.

## Gender input audit

The current XGBoost artifact and a comparison pipeline built with `include_gender=False` use the same 45,000 training rows, 5,000 test rows, hyperparameters, and 50% classification cutoff. Gender remains available for grouping test outcomes and is excluded from the comparison model's estimator inputs.

| Input set | ROC–AUC | Brier score | Classification errors |
| --- | ---: | ---: | ---: |
| With gender | 0.96096 | 0.07540 | 557 / 5,000 |
| Without gender | 0.96107 | 0.07535 | 543 / 5,000 |

| Dataset group | Test records | False positive rate, with → without | False negative rate, with → without |
| --- | ---: | ---: | ---: |
| Female | 2,445 | 11.86% → 11.73% | 11.09% → 10.30% |
| Male | 2,555 | 10.64% → 10.33% | 10.88% → 10.88% |

False positive rates use students labelled not placed as the denominator. False negative rates use students labelled placed. Each reported denominator exceeds 30. The results support evaluating the gender-free candidate on a later batch before rolling it out. The served artifact retains its current input configuration.

## Quiz score compatibility

The CSV records Coding_Skills and Communication_Skills as integers from 1 to 10. The supplied files do not describe how those ratings were assigned. Placify scores the latest 15-question assessment as a percentage correct, with question difficulty varying by attempt. The API divides by 10, rounds, and clamps to 1–10. This aligns the numeric range, but there is no evidence that the measures are equivalent. To check the mapping, collect paired quiz attempts and independently assessed skills for the same students, then measure how well the mapped scores agree across difficulty levels.
