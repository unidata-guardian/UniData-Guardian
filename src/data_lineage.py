from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

TABLE = "data_lineage"


def initialise_lineage_db(db_path):
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as con:
        con.execute(f'''
            CREATE TABLE IF NOT EXISTS {TABLE} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_timestamp TEXT NOT NULL,
                dataset_name TEXT NOT NULL,
                operation_type TEXT NOT NULL,
                description TEXT NOT NULL,
                affected_columns TEXT NOT NULL DEFAULT '',
                records_affected INTEGER NOT NULL DEFAULT 0,
                activity_status TEXT NOT NULL,
                notes TEXT NOT NULL DEFAULT ''
            )
        ''')
        con.commit()


def add_lineage_record(db_path, *, dataset_name, operation_type, description,
                       affected_columns=(), records_affected=0,
                       activity_status="Completed", notes="", event_timestamp=None):
    for label, value in {
        "Dataset name": dataset_name,
        "Operation type": operation_type,
        "Description": description,
        "Activity status": activity_status,
    }.items():
        if not str(value).strip():
            raise ValueError(f"{label} is required.")
    if isinstance(records_affected, bool) or int(records_affected) < 0:
        raise ValueError("Records affected must be a non-negative whole number.")

    initialise_lineage_db(db_path)
    timestamp = event_timestamp or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    columns = ", ".join(str(c).strip() for c in affected_columns if str(c).strip())
    with closing(sqlite3.connect(db_path)) as con:
        cur = con.execute(
            f'''INSERT INTO {TABLE}
            (event_timestamp, dataset_name, operation_type, description,
             affected_columns, records_affected, activity_status, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
            (timestamp, dataset_name.strip(), operation_type.strip(),
             description.strip(), columns, int(records_affected),
             activity_status.strip(), str(notes).strip())
        )
        con.commit()
        return int(cur.lastrowid)


def get_lineage_records(db_path, *, dataset_name=None, activity_status=None,
                        operation_type=None):
    initialise_lineage_db(db_path)
    query = f"SELECT * FROM {TABLE} WHERE 1=1"
    params = []
    for value, column, all_value in (
        (dataset_name, "dataset_name", "All datasets"),
        (activity_status, "activity_status", "All statuses"),
        (operation_type, "operation_type", "All operations"),
    ):
        if value and value != all_value:
            query += f" AND {column} = ?"
            params.append(value)
    query += " ORDER BY id DESC"
    with closing(sqlite3.connect(db_path)) as con:
        return pd.read_sql_query(query, con, params=params)


def get_lineage_summary(db_path):
    df = get_lineage_records(db_path)
    if df.empty:
        return dict(total_events=0, datasets_tracked=0, completed_events=0, records_covered=0)
    return {
        "total_events": int(len(df)),
        "datasets_tracked": int(df.dataset_name.nunique()),
        "completed_events": int((df.activity_status == "Completed").sum()),
        "records_covered": int(df.records_affected.sum()),
    }


def render_data_lineage_page(st, source_data, db_path):
    initialise_lineage_db(db_path)
    st.markdown(
        '''
        <style>
        .lineage-hero {
          padding: 1.25rem 1.4rem; border: 1px solid rgba(150,117,245,.34);
          border-radius: 16px;
          background: linear-gradient(115deg, rgba(150,117,245,.17), rgba(72,169,166,.08));
          margin-bottom: 1rem;
        }
        .lineage-kicker { text-transform:uppercase; letter-spacing:.12em;
          font-size:.70rem; font-weight:700; opacity:.72; }
        .lineage-hero h2 { margin:.35rem 0 .25rem 0; }
        .lineage-hero p { margin:0; opacity:.78; }
        </style>
        <div class="lineage-hero">
          <div class="lineage-kicker">Governance • Traceability • Audit</div>
          <h2>Data Lineage &amp; Transformation Tracking</h2>
          <p>Document data activities, preserve an auditable history and review dataset-level transformation records.</p>
        </div>
        ''', unsafe_allow_html=True
    )

    summary = get_lineage_summary(db_path)
    cards = st.columns(4)
    cards[0].metric("Total activities", f"{summary['total_events']:,}")
    cards[1].metric("Datasets tracked", f"{summary['datasets_tracked']:,}")
    cards[2].metric("Completed activities", f"{summary['completed_events']:,}")
    cards[3].metric("Records covered", f"{summary['records_covered']:,}")

    st.markdown("### Record a lineage activity")
    datasets = list(source_data.keys())
    if not datasets:
        st.warning("No source datasets are currently available.")
        return

    with st.form("data_lineage_activity_form", clear_on_submit=True):
        left, right = st.columns(2)
        dataset = left.selectbox("Source dataset", datasets)
        operation = right.selectbox("Activity / transformation type", [
            "Data profiling", "Data cleaning", "Data validation",
            "Data standardisation", "Data transformation",
            "Migration preparation", "Other"
        ])
        df = source_data[dataset]
        columns = st.multiselect(
            "Affected columns", [str(c) for c in df.columns],
            help="Leave empty if the activity applies to the full dataset."
        )
        description = st.text_area(
            "Activity description",
            placeholder="Explain what was done, why it was required and the expected outcome.",
            max_chars=1500
        )
        c1, c2 = st.columns(2)
        count = c1.number_input(
            "Records affected / reviewed", min_value=0, max_value=10000000,
            value=int(len(df)), step=1
        )
        status = c2.selectbox("Activity status", ["Completed", "In progress", "Planned", "Failed"])
        notes = st.text_input("Additional notes (optional)", max_chars=500)
        submitted = st.form_submit_button("Save lineage activity", type="primary", use_container_width=True)

    if submitted:
        if not description.strip():
            st.error("Please enter an activity description before saving.")
        else:
            try:
                add_lineage_record(
                    db_path, dataset_name=dataset, operation_type=operation,
                    description=description, affected_columns=columns,
                    records_affected=int(count), activity_status=status, notes=notes
                )
                st.success("Lineage activity saved in the SQLite audit log.")
                st.rerun()
            except (ValueError, sqlite3.Error) as exc:
                st.error(f"Unable to save activity: {exc}")

    st.divider()
    st.markdown("### Lineage activity explorer")
    f1, f2, f3 = st.columns(3)
    dataset_filter = f1.selectbox("Filter dataset", ["All datasets"] + datasets, key="lineage_dataset_filter")
    status_filter = f2.selectbox("Filter status", ["All statuses", "Completed", "In progress", "Planned", "Failed"], key="lineage_status_filter")
    operations = ["All operations", "Data profiling", "Data cleaning", "Data validation",
                  "Data standardisation", "Data transformation", "Migration preparation", "Other"]
    operation_filter = f3.selectbox("Filter activity", operations, key="lineage_operation_filter")

    history = get_lineage_records(
        db_path, dataset_name=dataset_filter,
        activity_status=status_filter, operation_type=operation_filter
    )
    if history.empty:
        st.info("No lineage activities match these filters. Record an activity above to start the audit trail.")
    else:
        a, b = st.columns([0.9, 1.5])
        with a:
            st.markdown("#### Activity distribution")
            st.bar_chart(history["operation_type"].value_counts())
        with b:
            st.markdown("#### Latest activity")
            latest = history.iloc[0]
            st.write(f"**{latest['dataset_name']}** · {latest['operation_type']}")
            st.caption(f"{latest['event_timestamp']} · {latest['activity_status']}")
            st.write(latest["description"])
        st.markdown("#### Audit register")
        st.dataframe(history, use_container_width=True, hide_index=True)
        st.download_button(
            "Download lineage history (CSV)",
            history.to_csv(index=False).encode("utf-8-sig"),
            "unidata_guardian_data_lineage.csv", "text/csv"
        )

    st.markdown(
        '<div class="info-panel"><strong>Audit boundary:</strong> '
        'This page records activities entered by the user. It does not execute '
        'transformations, infer unrecorded history, or modify source CSV files.</div>',
        unsafe_allow_html=True
    )
