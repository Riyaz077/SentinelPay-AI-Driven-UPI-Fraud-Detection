# SentinelPay
### AI-Powered Real-Time UPI Fraud Detection and Financial Crime Intelligence Platform

SentinelPay is a portfolio-grade, production-inspired educational prototype for transaction monitoring, explainable heuristic risk scoring, supervised model evaluation, behavioural analytics, payment-network exploration, investigations and scenario simulation.

> **Important:** This project is not connected to UPI, banks, payment rails or real-time financial systems. The bundled dataset is synthetic. Risk indicators are not proof of fraud, and synthetic model scores do not establish real-world performance.

## Features
- Premium dark fintech Streamlit dashboard with 14 navigation modules.
- Reproducible synthetic UPI-like dataset generated on first launch.
- CSV, Excel, JSON, Parquet, TXT, XML, SQLite/DB and ZIP ingestion in dashboard.
- Automatic schema mapping, data quality report and dataset export.
- Transparent heuristic anomaly/risk indicators and reason codes.
- Optional Logistic Regression, Random Forest and HistGradientBoosting evaluation on a held-out split when binary labels exist.
- Behavioural profiling, NetworkX relationship analysis and coordinate mapping.
- SQLite-backed investigation and alert registers.
- Hypothetical scenario studio.
- Separate FastAPI service with OpenAPI docs.

## Quick start (Windows / VS Code)
```powershell
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run dashboard/app.py
```
Open the local URL printed by Streamlit.

## Start the API (second terminal)
```powershell
.venv\Scripts\activate
uvicorn api.main:app --reload --port 8000
```
API docs: `http://127.0.0.1:8000/docs`

## Sample datasets
Create reproducible CSV, Excel and JSON files:
```powershell
python scripts/generate_samples.py
```
Generated sample data is synthetic and uses seed 42.

## Project structure
```text
SentinelPay/
├── api/                  # FastAPI application
├── dashboard/            # Streamlit UI and reusable components
├── assets/               # Logo and favicon
├── data/sample/          # Generated demo datasets
├── docs/                 # Technical documentation
├── models/               # Reserved for persisted model artifacts
├── reports/              # Reserved for exported reports
├── scripts/              # Dataset generation utilities
├── src/sentinelpay/      # Shared data and intelligence logic
├── tests/                # Automated tests
├── requirements.txt
└── README.md
```

## Methodology
The baseline risk engine calculates transparent signals from amount outliers, sender activity, failed status and overnight timing. It combines these into an illustrative 0–100 risk index. This is a heuristic score, not a calibrated probability. Supervised models use a stratified held-out split and report precision, recall, F1, ROC-AUC and PR-AUC when labels are available. The prototype uses a compact feature set and should be extended with time-aware validation and robust leakage review before any operational use.

## Data dictionary
| Field | Meaning |
|---|---|
| transaction_id | Synthetic transaction reference |
| sender_id | Payer/account pseudonym |
| beneficiary_id | Payee/account pseudonym |
| amount | Transaction amount in INR |
| timestamp | Event timestamp |
| transaction_type | P2P / P2M / BILL |
| transaction_status | SUCCESS / FAILED |
| device_id | Synthetic device identifier |
| latitude / longitude | Synthetic coordinates around Chennai |
| fraud_label | Synthetic binary label; 1 indicates injected suspicious pattern |

## Security and privacy
- Never upload UPI PINs, OTPs, passwords, authentication tokens or payment credentials.
- Use pseudonymized data for demonstrations.
- Uploaded files are processed locally by the dashboard; database records contain investigation notes and alert metadata.
- This is not a hardened production deployment. Add authentication, authorization, encryption at rest, retention controls, rate limits and secrets management before exposure.

## Limitations
- No live UPI integration or transaction interception.
- The default dataset and labels are synthetic.
- Heuristic scoring is not calibrated.
- The model comparison is a demonstration, not production model governance.
- SHAP-based explanations are not implemented; transparent rule-based reason codes are used instead.
- XLS support depends on the installed Excel engine; Parquet requires PyArrow.
- SQLite upload reads the first table only; ZIP upload reads the first supported member.

## Deployment
Deploy the Streamlit dashboard and FastAPI API as separate services or run the API privately behind an authenticated gateway. Configure persistent storage for the SQLite database and avoid ephemeral filesystems for durable case records. Streamlit Community Cloud does not automatically provision a separately managed FastAPI service.

## Author
**Mohamed Riyaz S.**  
Integrated M.Tech – Computer Science and Engineering (Business Analytics)  
Vellore Institute of Technology (VIT), Chennai.
