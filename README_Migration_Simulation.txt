# UniData Guardian — Migration Simulation & Reconciliation

## Files
- `app.py` — updated Streamlit dashboard with a new Migration Simulation & Reconciliation page.
- `src/migration_simulation.py` — read-only CSV-to-SQLite reconciliation engine.
- `tests/test_migration_simulation.py` — focused automated tests for the new module.

## Install into the existing project
Extract this ZIP into `D:\UniData_Guardian` and allow `app.py` to be overwritten.
The navigation menu includes the new page entry as well as its page implementation.
The archive keeps the `src` and `tests` folder paths.

## What the feature does
- Compares students, courses and enrolments CSV files against their corresponding SQLite staging tables.
- Checks source/staging record counts and schema columns.
- Compares values by the dataset business key and reports missing, extra, duplicate-count and field-value differences.
- Provides summary and detailed CSV downloads in the dashboard.

## Safety boundary
The reconciliation engine only reads CSV and SQLite data. It does not alter source files, update staging tables, perform data cleansing, or execute a production migration.

## Start the dashboard
From Command Prompt:
```cmd
cd /d D:\UniData_Guardian
py -m streamlit run app.py
```

Automated tests are included but intentionally not run as part of this delivery, in line with the agreed plan to complete implementation first and perform the full test cycle at the end.
