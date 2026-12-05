import sqlite3
from pathlib import Path
DB_PATH = Path(__file__).resolve().parents[2] / "sentinelpay.db"

def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS investigations(
          id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT, severity TEXT,
          status TEXT DEFAULT 'New', analyst TEXT, notes TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS alerts(
          id INTEGER PRIMARY KEY AUTOINCREMENT, transaction_id TEXT UNIQUE, priority TEXT,
          risk_score REAL, reasons TEXT, status TEXT DEFAULT 'Open',
          created_at TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
def create_case(txid,severity,analyst,notes):
    with connect() as c:
        c.execute("INSERT INTO investigations(transaction_id,severity,analyst,notes) VALUES(?,?,?,?)",(txid,severity,analyst,notes))
def list_cases():
    with connect() as c: return [dict(r) for r in c.execute("SELECT * FROM investigations ORDER BY id DESC")]
def sync_alerts(df):
    with connect() as c:
        for _,r in df[df["risk_score"]>=65].iterrows():
            c.execute("INSERT OR IGNORE INTO alerts(transaction_id,priority,risk_score,reasons) VALUES(?,?,?,?)",
                      (str(r.get("transaction_id","")),str(r["risk_level"]),float(r["risk_score"]),str(r["risk_reasons"])))
def list_alerts():
    with connect() as c: return [dict(r) for r in c.execute("SELECT * FROM alerts ORDER BY id DESC LIMIT 300")]
