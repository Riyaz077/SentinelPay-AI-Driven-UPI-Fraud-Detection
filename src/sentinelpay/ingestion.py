from pathlib import Path
import io, json, sqlite3, zipfile
import pandas as pd

ALIASES = {
 "transaction_id":["transaction_id","txn_id","transactionid","id","reference"],
 "sender_id":["sender_id","sender","payer_id","customer_id","from_account","source"],
 "beneficiary_id":["beneficiary_id","receiver_id","payee_id","merchant_id","to_account","destination"],
 "amount":["amount","txn_amount","transaction_amount","value","payment_amount"],
 "timestamp":["timestamp","datetime","transaction_time","txn_time","date","created_at"],
 "transaction_type":["transaction_type","type","payment_type"],
 "transaction_status":["transaction_status","status","payment_status"],
 "device_id":["device_id","device","terminal_id"],
 "latitude":["latitude","lat"], "longitude":["longitude","lon","lng"],
 "fraud_label":["fraud_label","is_fraud","fraud","label","target"]
}

def read_upload(uploaded, filename: str):
    ext = Path(filename).suffix.lower()
    raw = uploaded.getvalue() if hasattr(uploaded, "getvalue") else uploaded
    if ext == ".csv": return pd.read_csv(io.BytesIO(raw))
    if ext in (".xlsx", ".xls"): return pd.read_excel(io.BytesIO(raw))
    if ext == ".json": return pd.read_json(io.BytesIO(raw))
    if ext == ".parquet": return pd.read_parquet(io.BytesIO(raw))
    if ext in (".txt",): return pd.read_csv(io.BytesIO(raw), sep=None, engine="python")
    if ext == ".xml": return pd.read_xml(io.BytesIO(raw))
    if ext in (".sqlite", ".db"):
        path = Path("/tmp/sentinelpay_upload.sqlite")
        path.write_bytes(raw)
        with sqlite3.connect(path) as con:
            tables = pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", con)
            if tables.empty: raise ValueError("SQLite file contains no tables.")
            return pd.read_sql(f'SELECT * FROM "{tables.iloc[0,0]}"', con)
    if ext == ".zip":
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            candidates = [x for x in z.namelist() if Path(x).suffix.lower() in [".csv",".xlsx",".json",".parquet"]]
            if not candidates: raise ValueError("ZIP contains no supported dataset.")
            name = candidates[0]
            data = z.read(name)
            return read_upload(data, name)
    raise ValueError(f"Unsupported file type: {ext}")

def map_columns(df):
    normalized = {str(c).strip().lower().replace(" ","_"): c for c in df.columns}
    mapping = {}
    for target, aliases in ALIASES.items():
        for alias in aliases:
            if alias in normalized:
                mapping[target] = normalized[alias]; break
    return mapping

def standardize(df, manual=None):
    df = df.copy()
    mapping = map_columns(df)
    if manual:
        mapping.update({k:v for k,v in manual.items() if v in df.columns})
    rename = {v:k for k,v in mapping.items() if v in df.columns}
    df = df.rename(columns=rename)
    if "amount" in df:
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    if "timestamp" in df:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce", utc=True).dt.tz_convert(None)
    if "fraud_label" in df:
        df["fraud_label"] = pd.to_numeric(df["fraud_label"], errors="coerce")
    return df, mapping

def validation_report(df):
    return {
        "rows": int(len(df)), "columns": int(len(df.columns)),
        "duplicates": int(df.duplicated().sum()),
        "missing": {str(k): int(v) for k,v in df.isna().sum().items()},
        "invalid_amounts": int((df["amount"].isna() | (df["amount"] < 0)).sum()) if "amount" in df else None,
        "invalid_timestamps": int(df["timestamp"].isna().sum()) if "timestamp" in df else None
    }
