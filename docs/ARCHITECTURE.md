# Architecture
The Streamlit dashboard and FastAPI service both import shared logic from `src/sentinelpay`. The ingestion module maps common source column aliases into a normalized schema. The generator supplies a deterministic synthetic dataset. The engine creates interpretable heuristic risk indicators and optionally trains supervised classifiers when valid binary labels are present. SQLite persists investigation cases and deduplicated high-risk alerts.

## Trust boundaries
Uploaded datasets are untrusted input. Validate file type and schema, avoid secrets, and use pseudonymous identifiers. Never interpret heuristic risk as proof of fraud. Synthetic labels are not ground truth.
