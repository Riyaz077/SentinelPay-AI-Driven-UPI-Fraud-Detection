import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pandas as pd
from sentinelpay.generator import generate_transactions
from sentinelpay.engine import score_transactions
from sentinelpay.ingestion import standardize
from sentinelpay.database import init_db,list_alerts,list_cases,create_case,sync_alerts

app=FastAPI(title="SentinelPay API",version="1.0.0",description="Educational payment-risk intelligence API.")
init_db()
DATA=generate_transactions()
class PredictionRequest(BaseModel):
    transactions: list[dict]
class CaseRequest(BaseModel):
    transaction_id:str
    severity:str="Medium"
    analyst:str=""
    notes:str=""

@app.get("/health")
def health(): return {"status":"ok","service":"sentinelpay-api"}
@app.get("/transactions")
def transactions(limit:int=100):
    return score_transactions(DATA).head(max(1,min(limit,1000))).to_dict(orient="records")
@app.post("/transactions/upload")
async def upload(file:UploadFile=File(...)):
    global DATA
    try:
        content=await file.read()
        ext=file.filename.rsplit(".",1)[-1].lower()
        import io
        if ext=="csv": df=pd.read_csv(io.BytesIO(content))
        elif ext in ("xlsx","xls"): df=pd.read_excel(io.BytesIO(content))
        elif ext=="json": df=pd.read_json(io.BytesIO(content))
        else: raise ValueError("API upload currently supports CSV, XLSX and JSON.")
        DATA,_=standardize(df)
        return {"rows":len(DATA),"columns":list(DATA.columns)}
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/predict")
def predict(payload:dict):
    try: return score_transactions(pd.DataFrame([payload])).to_dict(orient="records")[0]
    except Exception as e: raise HTTPException(400,str(e))
@app.post("/predict/batch")
def predict_batch(payload:PredictionRequest):
    try: return score_transactions(pd.DataFrame(payload.transactions)).to_dict(orient="records")
    except Exception as e: raise HTTPException(400,str(e))
@app.get("/fraud-alerts")
def fraud_alerts(): return list_alerts()
@app.get("/risk-summary")
def risk_summary():
    d=score_transactions(DATA)
    return {"transactions":len(d),"risk_distribution":d.risk_level.value_counts().to_dict(),"high_risk":int((d.risk_score>=65).sum())}
@app.get("/models")
def models(): return {"available":["heuristic-risk-engine"],"supervised":"train in dashboard when labelled dataset is available"}
@app.get("/investigations")
def investigations(): return list_cases()
@app.post("/investigations")
def add_case(payload:CaseRequest):
    create_case(payload.transaction_id,payload.severity,payload.analyst,payload.notes)
    return {"created":True}
