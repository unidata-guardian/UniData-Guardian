"""Read-only dataset and column metadata catalogue for UniData Guardian."""
from __future__ import annotations
from pathlib import Path
import sqlite3
import pandas as pd

SENSITIVITY_RULES = {
    "personal": ("name", "email", "address", "phone", "dob", "date_of_birth"),
    "academic": ("cgpa", "grade", "score", "student", "course", "enrolment", "department", "credit", "status"),
}

def classify_column(column: str) -> str:
    name = column.lower()
    if any(token in name for token in SENSITIVITY_RULES["personal"]):
        return "Personal"
    if any(token in name for token in SENSITIVITY_RULES["academic"]):
        return "Academic"
    return "General"

def build_catalog(source_data: dict[str, pd.DataFrame], db_path: str | Path | None = None) -> pd.DataFrame:
    rows = []
    for dataset, frame in source_data.items():
        for column in frame.columns:
            series = frame[column]
            rows.append({
                "dataset": dataset,
                "column": str(column),
                "data_type": str(series.dtype),
                "records": int(len(frame)),
                "missing_values": int(series.isna().sum()),
                "blank_values": int(series.astype(str).str.strip().eq("").sum()),
                "distinct_values": int(series.nunique(dropna=True)),
                "sensitivity": classify_column(str(column)),
                "source": "CSV source dataset",
            })
    if db_path:
        path = Path(db_path)
        if path.is_file():
            try:
                with sqlite3.connect(str(path)) as connection:
                    tables = pd.read_sql_query("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name", connection)["name"].tolist()
                    for table in tables:
                        safe_table = table.replace('"', '""')
                        schema = pd.read_sql_query(f'PRAGMA table_info("{safe_table}")', connection)
                        count = int(pd.read_sql_query(f'SELECT COUNT(*) AS n FROM "{safe_table}"', connection).iloc[0, 0])
                        for _, item in schema.iterrows():
                            rows.append({
                                "dataset": table,
                                "column": str(item["name"]),
                                "data_type": str(item["type"] or "unspecified"),
                                "records": count,
                                "missing_values": None,
                                "blank_values": None,
                                "distinct_values": None,
                                "sensitivity": classify_column(str(item["name"])),
                                "source": "SQLite table schema",
                            })
            except (sqlite3.Error, pd.errors.DatabaseError):
                pass
    columns = ["dataset", "column", "data_type", "records", "missing_values", "blank_values", "distinct_values", "sensitivity", "source"]
    return pd.DataFrame(rows, columns=columns)

def render_data_catalog_page(st, source_data, db_path):
    catalog = build_catalog(source_data, db_path)
    if catalog.empty:
        st.info("No source dataset or database metadata is currently available.")
        return
    a, b, c, d = st.columns(4)
    a.metric("Datasets / Tables", int(catalog["dataset"].nunique()))
    b.metric("Metadata Fields", int(len(catalog)))
    c.metric("Personal Fields", int((catalog["sensitivity"] == "Personal").sum()))
    d.metric("Academic Fields", int((catalog["sensitivity"] == "Academic").sum()))
    st.markdown("### Search and filter catalogue")
    query = st.text_input("Search dataset, column or data type", key="catalog_search").strip().lower()
    sensitivity = st.multiselect("Sensitivity classification", ["Personal", "Academic", "General"], default=["Personal", "Academic", "General"], key="catalog_sensitivity")
    filtered = catalog[catalog["sensitivity"].isin(sensitivity)]
    if query:
        mask = filtered.astype(str).apply(lambda col: col.str.lower().str.contains(query, regex=False)).any(axis=1)
        filtered = filtered[mask]
    st.dataframe(filtered, use_container_width=True, hide_index=True)
    st.download_button("Download Metadata Catalogue (CSV)", catalog.to_csv(index=False).encode("utf-8-sig"), "unidata_guardian_metadata_catalogue.csv", "text/csv", use_container_width=True)
    st.markdown("### Classification guidance")
    st.caption("Classification is inferred from column names using transparent keyword rules. It is an initial review aid, not a confirmed legal classification or substitute for data-owner approval.")
    with st.expander("View complete metadata catalogue"):
        st.dataframe(catalog, use_container_width=True, hide_index=True)
