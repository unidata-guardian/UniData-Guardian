from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path

import pandas as pd


def build_governance_assessment(source_data: dict, db_path: str | Path) -> pd.DataFrame:
    """Return a transparent, evidence-led governance control assessment.

    Statuses describe evidence visible in this prototype, not legal compliance.
    """
    db_path = Path(db_path)
    tables: set[str] = set()
    if db_path.exists():
        with closing(sqlite3.connect(db_path)) as con:
            tables = {
                row[0]
                for row in con.execute("SELECT name FROM sqlite_master WHERE type='table'")
            }

    has_lineage = "data_lineage" in tables
    staging_tables = {"staging_students", "staging_courses", "staging_enrolments"}
    staging_count = len(staging_tables.intersection(tables))
    source_count = len(source_data or {})

    controls = [
        {"control": "Data inventory and scope", "area": "Accountability",
         "status": "Evidenced" if source_count else "Not evidenced",
         "evidence": f"{source_count} source dataset(s) supplied to the dashboard." if source_count else "No source datasets were supplied to the assessment function.",
         "recommended_action": "Maintain an owner, purpose and approved-use statement for each dataset."},
        {"control": "Staging data separation", "area": "Integrity",
         "status": "Evidenced" if staging_count == 3 else ("Partial" if staging_count else "Not evidenced"),
         "evidence": f"{staging_count} of 3 expected SQLite staging tables are present.",
         "recommended_action": "Document controlled promotion from staging to any production environment."},
        {"control": "Activity traceability", "area": "Auditability",
         "status": "Evidenced" if has_lineage else "Not evidenced",
         "evidence": "A data_lineage table is present for recording user-entered activity." if has_lineage else "The data_lineage table is not present in the inspected database.",
         "recommended_action": "Record actor identity, event time, action, outcome and change reference; verify records are complete."},
        {"control": "Read-only analytical boundaries", "area": "Integrity", "status": "Evidenced",
         "evidence": "The governance assessment reads supplied data and database metadata; it does not update source records.",
         "recommended_action": "Keep analytical and remediation actions separated, with explicit approval before any write operation."},
        {"control": "Access control and user authentication", "area": "Security", "status": "Not evidenced",
         "evidence": "Authentication and role-based access controls are not verified by this prototype assessment; no supporting evidence was supplied.",
         "recommended_action": "Add authenticated identities, least-privilege roles and access reviews before deployment with real student data."},
        {"control": "Encryption and secure secrets handling", "area": "Security", "status": "Not evidenced",
         "evidence": "Encryption at rest/in transit and secrets-management configuration are not verified by this module.",
         "recommended_action": "Use managed secrets, encrypted storage and HTTPS in the deployment environment; verify configuration independently."},
        {"control": "Retention and secure disposal", "area": "Privacy", "status": "Not evidenced",
         "evidence": "No retention schedule or disposal evidence is available in the inspected project state.",
         "recommended_action": "Define retention periods, deletion approval and verifiable disposal procedures."},
        {"control": "Data minimisation and purpose limitation", "area": "Privacy",
         "status": "Partial" if source_count else "Not evidenced",
         "evidence": "The dashboard operates on the supplied academic datasets; a formal purpose/necessity review is not evidenced.",
         "recommended_action": "Document the purpose and lawful basis, remove unnecessary fields and restrict secondary use."},
        {"control": "Human review of analytical flags", "area": "Fairness and oversight", "status": "Evidenced",
         "evidence": "Anomaly and quality outputs are presented as review signals, not automated decisions about students.",
         "recommended_action": "Require trained staff to verify context and record decisions before taking consequential action."},
    ]
    return pd.DataFrame(controls, columns=["control", "area", "status", "evidence", "recommended_action"])


def render_governance_audit_page(st, source_data: dict, db_path: str | Path) -> None:
    assessment = build_governance_assessment(source_data, db_path)
    evidenced = int((assessment["status"] == "Evidenced").sum())
    partial = int((assessment["status"] == "Partial").sum())
    gaps = int((assessment["status"] == "Not evidenced").sum())
    st.markdown(
        """<div class="info-panel"><strong>Assessment boundary:</strong> This is an
        evidence-led prototype control review, not a certification, legal opinion or
        guarantee of GDPR compliance. ‘Not evidenced’ means the control was not verified
        from the inspected prototype; it does not prove that an organisation lacks it.</div>""",
        unsafe_allow_html=True,
    )
    cols = st.columns(3)
    cols[0].metric("Evidenced controls", evidenced)
    cols[1].metric("Partial controls", partial)
    cols[2].metric("Controls not evidenced", gaps)
    st.subheader("Governance control register")
    st.dataframe(assessment, use_container_width=True, hide_index=True)
    st.subheader("Priority improvement actions")
    gaps_frame = assessment[assessment["status"] != "Evidenced"]
    for _, row in gaps_frame.iterrows():
        with st.expander(f"{row['area']} · {row['control']} · {row['status']}"):
            st.write(row["evidence"])
            st.markdown(f"**Recommended action:** {row['recommended_action']}")
    st.download_button(
        "Download governance assessment (CSV)",
        data=assessment.to_csv(index=False).encode("utf-8-sig"),
        file_name="unidata_guardian_governance_assessment.csv",
        mime="text/csv",
        use_container_width=True,
    )
