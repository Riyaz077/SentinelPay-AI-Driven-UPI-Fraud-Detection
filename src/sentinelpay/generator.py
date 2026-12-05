from __future__ import annotations
import numpy as np
import pandas as pd

def generate_transactions(n: int = 5000, seed: int = 42) -> pd.DataFrame:
    """Create reproducible UPI-like synthetic data. Labels are simulated, not real-world truth."""
    rng = np.random.default_rng(seed)
    senders = [f"U{v:05d}" for v in rng.integers(1, max(50, n//8), n)]
    beneficiaries = [f"M{v:05d}" for v in rng.integers(1, max(40, n//10), n)]
    amounts = np.round(np.clip(rng.lognormal(6.2, 1.0, n), 10, 150000), 2)
    times = pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 180*24*60, n), unit="m")
    fraud = rng.random(n) < 0.035
    # Inject synthetic patterns without pretending these are observed real frauds.
    amounts[fraud] *= rng.uniform(2.0, 7.0, fraud.sum())
    status = np.where(rng.random(n) < 0.985, "SUCCESS", "FAILED")
    device = [f"D{v:04d}" for v in rng.integers(1, max(30, n//20), n)]
    lat = 12.97 + rng.normal(0, .12, n)
    lon = 80.24 + rng.normal(0, .12, n)
    df = pd.DataFrame({
        "transaction_id": [f"TX{i:08d}" for i in range(n)],
        "sender_id": senders, "beneficiary_id": beneficiaries,
        "amount": amounts, "timestamp": times, "transaction_type": rng.choice(["P2P","P2M","BILL"], n),
        "transaction_status": status, "device_id": device, "latitude": lat, "longitude": lon,
        "fraud_label": fraud.astype(int)
    }).sort_values("timestamp").reset_index(drop=True)
    return df
