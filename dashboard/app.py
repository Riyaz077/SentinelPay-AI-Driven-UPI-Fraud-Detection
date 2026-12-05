
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import streamlit as st
import pandas as pd
import numpy as np

from sentinelpay.generator import generate_transactions
from sentinelpay.ingestion import read_upload, standardize, validation_report
from sentinelpay.engine import score_transactions, train_models
from sentinelpay.database import (
    init_db, sync_alerts, list_alerts, create_case, list_cases
)
from sentinelpay.network import build_network, network_summary
from components.theme import inject, hero
from components.footer import render as footer


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="SentinelPay | Financial Intelligence",
    page_icon=str(ROOT / "assets/favicon.png"),
    layout="wide",
    initial_sidebar_state="expanded"
)

inject()
init_db()


# ============================================================
# PREMIUM WORKSPACE NAVIGATION CSS
# ============================================================

st.markdown("""
<style>

/* =========================================
   SIDEBAR FOUNDATION
   ========================================= */

section[data-testid="stSidebar"] {
    background: #080D17 !important;
    border-right: 1px solid rgba(255,255,255,0.07);
}

section[data-testid="stSidebar"] > div {
    padding-top: 1.5rem;
}

/* Sidebar brand */
section[data-testid="stSidebar"] h2 {
    color: #F1F5F9 !important;
    font-size: 23px !important;
    font-weight: 750 !important;
    letter-spacing: -0.8px !important;
    margin-bottom: 2px !important;
}

section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    color: #687589 !important;
    font-size: 10px !important;
    letter-spacing: 1.5px !important;
    font-weight: 600 !important;
}

/* Sidebar dividers */
section[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.075) !important;
    margin-top: 18px !important;
    margin-bottom: 18px !important;
}


/* =========================================
   WORKSPACE NAVIGATION
   ========================================= */

/* Navigation group */
section[data-testid="stSidebar"] div[role="radiogroup"] {
    display: flex !important;
    flex-direction: column !important;
    gap: 5px !important;
    padding: 5px 0 !important;
    width: 100% !important;
}

/* Navigation items */
section[data-testid="stSidebar"] div[role="radiogroup"] label {
    position: relative !important;
    display: flex !important;
    align-items: center !important;
    min-height: 42px !important;
    width: 100% !important;
    padding: 0 13px !important;
    margin: 0 !important;

    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: 8px !important;

    color: #8995A8 !important;
    font-size: 12.5px !important;
    font-weight: 500 !important;
    letter-spacing: 0.1px !important;

    cursor: pointer !important;
    transition:
        background 180ms ease,
        color 180ms ease,
        border-color 180ms ease,
        transform 180ms ease !important;
}

/* Hide radio indicators */
section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
    display: none !important;
}

/* Remove default radio input appearance */
section[data-testid="stSidebar"] div[role="radiogroup"] label input {
    display: none !important;
}

/* Navigation text */
section[data-testid="stSidebar"] div[role="radiogroup"] label p {
    color: inherit !important;
    font-size: 12.5px !important;
    font-weight: inherit !important;
    margin: 0 !important;
    line-height: 1.4 !important;
}

/* Hover */
section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
    background: rgba(255,255,255,0.045) !important;
    border-color: rgba(255,255,255,0.055) !important;
    color: #F1F5F9 !important;
    transform: translateX(3px);
}

/* Active navigation item */
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
    background: linear-gradient(
        100deg,
        rgba(34,197,94,0.14),
        rgba(34,197,94,0.035)
    ) !important;

    border: 1px solid rgba(34,197,94,0.19) !important;
    color: #E6FCEF !important;
    font-weight: 650 !important;

    box-shadow: inset 3px 0 0 #22C55E !important;
}

/* Active text */
section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {
    color: #E6FCEF !important;
    font-weight: 650 !important;
}

/* Focus accessibility */
section[data-testid="stSidebar"] div[role="radiogroup"] label:focus-within {
    outline: 2px solid rgba(34,197,94,0.4) !important;
    outline-offset: 2px !important;
}

/* =========================================
   SIDEBAR SYSTEM STATUS
   ========================================= */

section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #A5B0C0;
}

/* =========================================
   SCROLLBAR
   ========================================= */

section[data-testid="stSidebar"] ::-webkit-scrollbar {
    width: 5px;
}

section[data-testid="stSidebar"] ::-webkit-scrollbar-track {
    background: transparent;
}

section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb {
    background: #273448;
    border-radius: 10px;
}

section[data-testid="stSidebar"] ::-webkit-scrollbar-thumb:hover {
    background: #3B4C64;
}

/* =========================================
   RESPONSIVE
   ========================================= */

@media (max-width: 768px) {
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        min-height: 39px !important;
        padding: 0 11px !important;
        font-size: 12px !important;
    }
}

</style>
""", unsafe_allow_html=True)


# ============================================================
# SESSION STATE
# ============================================================

if "raw_df" not in st.session_state:
    st.session_state.raw_df = generate_transactions()
    st.session_state.dataset_name = "Synthetic demonstration dataset"

if "page" not in st.session_state:
    st.session_state.page = "Command Center"


# ============================================================
# WORKSPACE PAGES
# ============================================================

pages = [
    "Command Center",
    "Transaction Monitoring",
    "AI Fraud Detection",
    "Behavioural Intelligence",
    "Network Intelligence",
    "Risk Intelligence",
    "Explainable AI",
    "Geospatial Intelligence",
    "Investigation Center",
    "Fraud Simulation Studio",
    "Model Intelligence",
    "Data Management",
    "API Documentation",
    "System Settings"
]


# ============================================================
# SIDEBAR
# ============================================================

with st.sidebar:

    st.markdown("## ◈ SENTINELPAY")

    st.caption("PAYMENT SECURITY / INTELLIGENCE")

    st.markdown("---")

    st.markdown(
        """
        <div style="
            color:#64748B;
            font-size:10px;
            font-weight:700;
            letter-spacing:1.7px;
            padding:4px 0 9px 2px;
        ">
            WORKSPACE
        </div>
        """,
        unsafe_allow_html=True
    )

    selected = st.radio(
        "WORKSPACE",
        pages,
        index=pages.index(st.session_state.page),
        label_visibility="collapsed"
    )

    st.session_state.page = selected

    st.markdown("---")

    st.markdown("🟢 **System operational**")

    st.caption(f"Dataset · {st.session_state.dataset_name}")

    st.caption("Prototype / synthetic-ready")


# ============================================================
# DATA PROCESSING
# ============================================================

df = st.session_state.raw_df.copy()

scored = score_transactions(df)

sync_alerts(scored)


# ============================================================
# HEADER AND GLOBAL DATASET UPLOAD
# ============================================================

with st.container():

    c1, c2, c3 = st.columns([4, 2, 1])

    with c1:
        st.markdown("### ◈ SentinelPay")

        st.caption(
            "Intelligent fraud detection · behavioural analytics · financial intelligence"
        )

    with c2:
        st.caption("GLOBAL DATASET INGESTION")

        up = st.file_uploader(
            "Upload transactions",
            type=[
                "csv", "xlsx", "xls", "json", "parquet",
                "txt", "xml", "sqlite", "db", "zip"
            ],
            label_visibility="collapsed"
        )

    with c3:
        st.markdown("🟢 **ONLINE**")


# ============================================================
# FILE UPLOAD PROCESSING
# ============================================================

if up is not None:

    try:
        loaded = read_upload(up, up.name)

        clean, mapping = standardize(loaded)

        st.session_state.raw_df = clean

        st.session_state.dataset_name = up.name

        st.success(
            f"Loaded {len(clean):,} rows · mapped {len(mapping)} fields. "
            "Review Data Management for validation."
        )

        st.rerun()

    except Exception as e:
        st.error(f"Upload failed: {e}")


# ============================================================
# PAGE HERO
# ============================================================

page = st.session_state.page

hero(
    page,
    {
        "Command Center":
            "Executive overview of transaction activity, model signals and investigation priorities.",

        "Transaction Monitoring":
            "Search, filter and inspect individual payment events.",

        "AI Fraud Detection":
            "Train and benchmark supervised models when valid labels are available.",

        "Behavioural Intelligence":
            "Identify deviations in payment timing, amount, frequency and account activity.",

        "Network Intelligence":
            "Explore sender-beneficiary relationships and potential suspicious structures.",

        "Risk Intelligence":
            "Review transparent, configurable heuristic risk indicators.",

        "Explainable AI":
            "Understand the signals contributing to each transaction's risk score.",

        "Geospatial Intelligence":
            "Inspect geographic patterns only when valid coordinates are supplied.",

        "Investigation Center":
            "Create and manage analyst review cases.",

        "Fraud Simulation Studio":
            "Run explicitly hypothetical what-if scenarios.",

        "Model Intelligence":
            "Inspect model availability, evaluation and dataset readiness.",

        "Data Management":
            "Review schema, quality, mapping and download the active dataset.",

        "API Documentation":
            "Run the optional FastAPI service and explore its OpenAPI documentation.",

        "System Settings":
            "Prototype configuration, privacy notes and operational information."
    }[page]
)


# ============================================================
# COMMAND CENTER
# ============================================================

if page == "Command Center":

    fraud_count = (
        int(
            pd.to_numeric(
                df.get("fraud_label", pd.Series(dtype=float)),
                errors="coerce"
            ).fillna(0).sum()
        )
        if "fraud_label" in df else None
    )

    k = st.columns(4)

    k[0].metric("Total transactions", f"{len(df):,}")

    k[1].metric(
        "Transaction value",
        f"₹{pd.to_numeric(df.get('amount', pd.Series(dtype=float)), errors='coerce').sum():,.0f}"
    )

    k[2].metric(
        "Labelled fraud",
        f"{fraud_count:,}" if fraud_count is not None else "Not available"
    )

    k[3].metric(
        "High / critical signals",
        f"{int((scored.risk_score >= 65).sum()):,}"
    )

    st.caption(
        "Labelled fraud is sourced only from the dataset. "
        "Risk signals are separate heuristic indicators and are not confirmed fraud."
    )

    a, b = st.columns(2)

    with a:

        st.markdown("#### Transaction activity")

        if "timestamp" in df:

            ts = pd.to_datetime(df.timestamp, errors="coerce")

            st.line_chart(
                ts.dropna().dt.floor("D").value_counts().sort_index()
            )

        else:
            st.info("Timestamp field unavailable.")

    with b:

        st.markdown("#### Risk classification")

        st.bar_chart(
            scored.risk_level.value_counts()
            .reindex(["Low", "Medium", "High", "Critical"])
            .fillna(0)
        )

    st.markdown("#### Latest high-risk signals")

    st.dataframe(
        scored.sort_values("risk_score", ascending=False).head(12),
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# TRANSACTION MONITORING
# ============================================================

elif page == "Transaction Monitoring":

    q = st.text_input("Search transaction / sender / beneficiary")

    c1, c2, c3 = st.columns(3)

    risk = c1.multiselect(
        "Risk level",
        ["Low", "Medium", "High", "Critical"],
        default=["High", "Critical"]
    )

    min_amt = c2.number_input(
        "Minimum amount (₹)",
        min_value=0.0,
        value=0.0
    )

    max_amt = c3.number_input(
        "Maximum amount (₹)",
        min_value=0.0,
        value=float(
            pd.to_numeric(
                df.get("amount", pd.Series([0])),
                errors="coerce"
            ).max() or 0
        )
    )

    view = scored.copy()

    if "risk_level" in view:
        view = view[view.risk_level.isin(risk)]

    if "amount" in view:
        view = view[
            pd.to_numeric(view.amount, errors="coerce").between(
                min_amt, max_amt
            )
        ]

    if q:

        cols = [
            c for c in [
                "transaction_id",
                "sender_id",
                "beneficiary_id"
            ] if c in view
        ]

        mask = pd.Series(False, index=view.index)

        for c in cols:
            mask |= view[c].astype(str).str.contains(
                q, case=False, na=False
            )

        view = view[mask]

    st.caption(f"{len(view):,} matching transactions")

    st.dataframe(
        view.sort_values("risk_score", ascending=False),
        use_container_width=True,
        hide_index=True
    )

    st.download_button(
        "Export filtered CSV",
        view.to_csv(index=False).encode(),
        "sentinelpay_filtered_transactions.csv",
        "text/csv"
    )


# ============================================================
# AI FRAUD DETECTION
# ============================================================

elif page == "AI Fraud Detection":

    st.write(
        "Supervised evaluation is enabled only when a binary "
        "`fraud_label` column with both classes is present. "
        "Metrics are calculated on a held-out stratified test split."
    )

    if st.button("Train and evaluate models", type="primary"):

        with st.spinner("Training models on the active dataset..."):

            result = train_models(df)

        if not result["available"]:

            st.warning(result["reason"])

        else:

            st.session_state.model_results = result["results"]

            st.success(
                f"Evaluation completed on {result['test_rows']} held-out records."
            )

    if "model_results" in st.session_state:

        metrics = pd.DataFrame(
            st.session_state.model_results
        ).T

        st.dataframe(
            metrics.drop(columns=["confusion_matrix"]),
            use_container_width=True
        )

        for name, row in st.session_state.model_results.items():

            st.write(f"**{name} confusion matrix**")

            st.dataframe(
                pd.DataFrame(
                    row["confusion_matrix"],
                    index=["Actual 0", "Actual 1"],
                    columns=["Predicted 0", "Predicted 1"]
                )
            )

    else:

        st.info(
            "No trained model metrics yet. Upload a labelled dataset "
            "or use the included synthetic dataset."
        )


# ============================================================
# BEHAVIOURAL INTELLIGENCE
# ============================================================

elif page == "Behavioural Intelligence":

    if "sender_id" not in df:

        st.warning(
            "Sender identifiers are required for account profiling."
        )

    else:

        prof = df.groupby("sender_id").agg(
            transaction_count=("sender_id", "size"),
            total_value=("amount", "sum"),
            average_value=("amount", "mean"),
            max_value=("amount", "max")
        ).sort_values(
            "transaction_count",
            ascending=False
        )

        st.markdown("#### Sender behavioural profiles")

        st.dataframe(
            prof.head(100),
            use_container_width=True
        )

        st.markdown("#### Rolling-window activity")

        if "timestamp" in df:

            x = df.copy()

            x["timestamp"] = pd.to_datetime(
                x.timestamp,
                errors="coerce"
            )

            x = x.dropna(
                subset=["timestamp"]
            ).set_index("timestamp")

            st.line_chart(
                x.resample("1h").size().rename("transactions")
            )

        else:

            st.info(
                "Timestamp unavailable; temporal profiling cannot be computed."
            )


# ============================================================
# NETWORK INTELLIGENCE
# ============================================================

elif page == "Network Intelligence":

    g = build_network(df)

    summary = network_summary(g)

    a, b, c = st.columns(3)

    a.metric("Accounts / entities", summary["nodes"])

    b.metric("Directed relationships", summary["edges"])

    c.metric(
        "Cycles (small graphs)",
        summary["cycles"]
        if summary["cycles"] is not None
        else "Skipped >300 nodes"
    )

    st.write("**Highest-connectivity entities**")

    st.dataframe(
        pd.DataFrame(
            summary["top_degree"],
            columns=["entity", "degree"]
        ),
        use_container_width=True
    )

    st.caption(
        "Network structures are investigation indicators, not proof of criminal activity."
    )

    if summary["nodes"] and summary["nodes"] <= 100:

        import matplotlib.pyplot as plt

        fig, ax = plt.subplots(figsize=(10, 6))

        pos = __import__("networkx").spring_layout(
            g,
            seed=42
        )

        __import__("networkx").draw_networkx(
            g,
            pos,
            ax=ax,
            node_size=150,
            font_size=6,
            arrows=True
        )

        ax.axis("off")

        st.pyplot(fig)

    else:

        st.info(
            "Graph rendering is limited to 100 nodes for browser performance."
        )


# ============================================================
# RISK INTELLIGENCE
# ============================================================

elif page == "Risk Intelligence":

    st.write(
        "Transparent heuristic risk scoring: amount outlier, sender activity, "
        "failed status and overnight timing. This is not a calibrated fraud probability."
    )

    thresholds = st.columns(3)

    low = thresholds[0].number_input(
        "Low upper bound",
        0, 99, 39
    )

    high = thresholds[1].number_input(
        "Medium upper bound",
        int(low) + 1, 100, 64
    )

    critical = thresholds[2].number_input(
        "High upper bound",
        int(high) + 1, 100, 84
    )

    v = scored.copy()

    v["risk_level"] = pd.cut(
        v.risk_score,
        [-1, low, high, critical, 100],
        labels=["Low", "Medium", "High", "Critical"]
    ).astype(str)

    st.bar_chart(v.risk_level.value_counts())

    st.dataframe(
        v.sort_values("risk_score", ascending=False).head(100),
        use_container_width=True
    )


# ============================================================
# EXPLAINABLE AI
# ============================================================

elif page == "Explainable AI":

    st.write(
        "Reason codes below are transparent heuristic explanations. "
        "SHAP is not claimed unless a compatible trained model is explicitly integrated."
    )

    st.dataframe(
        scored[
            [
                "transaction_id",
                "risk_score",
                "risk_level",
                "anomaly_score",
                "risk_reasons"
            ]
        ].sort_values(
            "risk_score",
            ascending=False
        ).head(100),
        use_container_width=True
    )


# ============================================================
# GEOSPATIAL INTELLIGENCE
# ============================================================

elif page == "Geospatial Intelligence":

    if {"latitude", "longitude"}.issubset(df.columns):

        geo = df.copy()

        geo["latitude"] = pd.to_numeric(
            geo.latitude,
            errors="coerce"
        )

        geo["longitude"] = pd.to_numeric(
            geo.longitude,
            errors="coerce"
        )

        geo = geo.dropna(
            subset=["latitude", "longitude"]
        )

        geo = geo[
            geo.latitude.between(-90, 90)
            & geo.longitude.between(-180, 180)
        ]

        st.metric("Valid coordinate records", len(geo))

        if len(geo):

            st.map(
                geo.rename(
                    columns={
                        "latitude": "lat",
                        "longitude": "lon"
                    }
                )[["lat", "lon"]]
            )

        else:

            st.warning("No valid coordinates found.")

    else:

        st.info(
            "Upload valid latitude and longitude fields to enable geographic analysis. "
            "No coordinates are fabricated."
        )


# ============================================================
# INVESTIGATION CENTER
# ============================================================

elif page == "Investigation Center":

    with st.form("case"):

        txid = st.text_input("Transaction ID")

        severity = st.selectbox(
            "Severity",
            ["Low", "Medium", "High", "Critical"],
            index=2
        )

        analyst = st.text_input("Assigned analyst")

        notes = st.text_area("Investigation notes")

        submitted = st.form_submit_button(
            "Create investigation case"
        )

    if submitted:

        if txid.strip():

            create_case(
                txid.strip(),
                severity,
                analyst,
                notes
            )

            st.success("Case created.")

        else:

            st.error("Enter a transaction ID.")

    st.markdown("#### Case register")

    st.dataframe(
        pd.DataFrame(list_cases()),
        use_container_width=True
    )

    st.markdown("#### Alert register")

    st.dataframe(
        pd.DataFrame(list_alerts()),
        use_container_width=True
    )


# ============================================================
# FRAUD SIMULATION STUDIO
# ============================================================

elif page == "Fraud Simulation Studio":

    st.caption(
        "Hypothetical scenario only — no real account or transaction is affected."
    )

    amount = st.slider(
        "Transaction amount (₹)",
        100, 250000, 75000,
        step=100
    )

    count = st.slider(
        "Transactions in short window",
        1, 50, 8
    )

    new_beneficiary = st.toggle("New beneficiary")

    device_change = st.toggle("Device change")

    failed = st.toggle("Repeated failed attempts")

    signal = min(
        100,
        amount / 250000 * 45
        + count / 50 * 25
        + new_beneficiary * 15
        + device_change * 10
        + failed * 10
    )

    st.metric(
        "Illustrative scenario risk index",
        f"{signal:.1f}/100"
    )

    st.progress(signal / 100)

    st.write(
        "Contributing assumptions:",
        ", ".join([
            x for x, v in [
                ("High amount", amount > 50000),
                ("Transaction burst", count > 5),
                ("New beneficiary", new_beneficiary),
                ("Device change", device_change),
                ("Failed attempts", failed)
            ] if v
        ]) or "No selected risk indicators"
    )


# ============================================================
# MODEL INTELLIGENCE
# ============================================================

elif page == "Model Intelligence":

    st.write("Model status")

    st.info(
        "Models are trained on demand from the active labelled dataset. "
        "No model is represented as production deployed."
    )

    if "model_results" in st.session_state:

        st.dataframe(
            pd.DataFrame(st.session_state.model_results).T
        )

    else:

        st.write("No evaluation run in this session.")

    st.write("Dataset class distribution")

    if "fraud_label" in df:

        st.bar_chart(
            df.fraud_label.value_counts(dropna=False)
        )

    else:

        st.warning(
            "No fraud labels. Supervised model evaluation is unavailable."
        )


# ============================================================
# DATA MANAGEMENT
# ============================================================

elif page == "Data Management":

    st.write(
        f"**Active dataset:** {st.session_state.dataset_name}"
    )

    report = validation_report(df)

    a, b, c = st.columns(3)

    a.metric("Rows", report["rows"])

    b.metric("Columns", report["columns"])

    c.metric("Duplicate rows", report["duplicates"])

    st.write("#### Detected schema mapping")

    from sentinelpay.ingestion import map_columns

    st.json(map_columns(df))

    st.write("#### Data quality report")

    st.json(report)

    st.write("#### Dataset preview")

    st.dataframe(
        df.head(100),
        use_container_width=True
    )

    st.download_button(
        "Download active dataset",
        df.to_csv(index=False).encode(),
        "sentinelpay_active_dataset.csv",
        "text/csv"
    )

    if st.button("Restore default synthetic dataset"):

        st.session_state.raw_df = generate_transactions()

        st.session_state.dataset_name = (
            "Synthetic demonstration dataset"
        )

        st.rerun()


# ============================================================
# API DOCUMENTATION
# ============================================================

elif page == "API Documentation":

    st.code(
        "uvicorn api.main:app --reload --port 8000",
        language="bash"
    )

    st.markdown(
        "FastAPI runs as a separate service. "
        "Open `http://127.0.0.1:8000/docs` after starting it."
    )

    st.write(
        "The API and dashboard share the same package-level generator and scoring logic."
    )


# ============================================================
# SYSTEM SETTINGS
# ============================================================

elif page == "System Settings":

    st.write("**Environment:** Local educational prototype")

    st.write("**Storage:** SQLite investigation and alert register")

    st.write(
        "**Privacy:** Do not upload credentials, UPI PINs, OTPs, passwords or real payment secrets."
    )

    st.write(
        "**Limitations:** UPI-like synthetic data; heuristic risk scores; "
        "no bank integration; no real-time payment rail access."
    )


# ============================================================
# FOOTER
# ============================================================

footer()
