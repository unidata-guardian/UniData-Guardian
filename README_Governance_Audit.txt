UNIDATA GUARDIAN — GOVERNANCE & AUDIT CENTRE

Installation
1. Back up the current app.py.
2. Extract the package into the project root, preserving folder paths.
3. The package includes an updated app.py, src/governance_audit.py and
   tests/test_governance_audit.py.

What it provides
- Evidence-led governance control register.
- Checks for source inventory, staging table presence and lineage-table presence.
- Explicit visibility of controls not evidenced by this prototype, including
  authentication/roles, encryption and retention/disposal.
- Recommended improvement actions and CSV export.

Important boundary
This is a prototype-level evidence review, not a GDPR certification, legal opinion,
security audit or proof of organisational compliance. 'Not evidenced' means this
module could not verify a control from the inspected project state. It does not
prove that an organisation lacks the control. No source CSV or staging records are
modified by this module.

Testing is intentionally deferred to the project's agreed final testing phase.
