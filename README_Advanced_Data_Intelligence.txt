# UniData Guardian — Advanced Data Intelligence Update

## Included files
- `app.py` — dashboard updated with an Advanced Data Intelligence navigation page. It retains the Migration Simulation & Reconciliation page.
- `src/advanced_data_intelligence.py` — read-only statistical profiling and explainable anomaly analysis.
- `tests/test_advanced_data_intelligence.py` — focused unit tests (not run during implementation, per the agreed end-of-project testing plan).

## Features
- Dataset completeness and blank-value overview.
- Numeric descriptive statistics and Tukey 1.5 × IQR potential-outlier screening.
- Categorical frequency, dominant-value and entropy summaries.
- Explainable signals for missing values, duplicate business keys, basic email-format anomalies and unmatched enrolment references.
- CSV export of the selected dataset's anomaly signals.

## Important interpretation boundary
This is a transparent statistical/rule-based analysis module. It is not a trained machine-learning model and does not make predictions. Outliers and anomaly signals are not automatically classified as errors. The module is read-only and does not edit source CSV files or database records.

## Installation
Extract this ZIP into `D:\UniData_Guardian` and allow `app.py` to be overwritten. The `src` and `tests` folders retain their paths.

## Testing
As agreed, the new tests are included but are not run now. Perform the complete test cycle after all implementation work is finished.
