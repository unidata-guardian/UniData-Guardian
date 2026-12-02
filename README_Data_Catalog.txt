UNIDATA GUARDIAN — DATA CATALOG & METADATA EXPLORER

This update adds a read-only metadata catalogue for loaded CSV source datasets and, when present, SQLite table schemas.

Features:
- Dataset/table and column inventory
- Inferred data type, record count, missing/blank count and distinct-value count for CSV sources
- SQLite table schema discovery and row counts (when the database exists)
- Transparent keyword-based Personal / Academic / General sensitivity suggestions
- Search, classification filters and CSV export

Limitations:
- Sensitivity labels are heuristic suggestions based on column names and require data-owner review.
- SQLite metadata rows do not calculate field-level null/distinct counts.
- The module does not alter source CSV files or database records.

Navigation: Data Catalog & Metadata Explorer
