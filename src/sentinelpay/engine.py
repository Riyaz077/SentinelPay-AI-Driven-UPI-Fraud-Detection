import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier, IsolationForest
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, precision_score, recall_score, f1_score,
                             roc_auc_score, average_precision_score, confusion_matrix)
from sklearn.ensemble import HistGradientBoostingClassifier

FEATURES = ["amount","hour","dayofweek","sender_txn_count","beneficiary_txn_count","is_failed"]

def engineer(df):
    x = df.copy()
    if "timestamp" in x:
        ts = pd.to_datetime(x["timestamp"], errors="coerce")
        x["hour"] = ts.dt.hour.fillna(12)
        x["dayofweek"] = ts.dt.dayofweek.fillna(0)
    else:
        x["hour"], x["dayofweek"] = 12, 0
    x["amount"] = pd.to_numeric(x.get("amount", pd.Series(0,index=x.index)), errors="coerce")
    x["sender_txn_count"] = x.groupby("sender_id")["sender_id"].transform("size") if "sender_id" in x else 1
    x["beneficiary_txn_count"] = x.groupby("beneficiary_id")["beneficiary_id"].transform("size") if "beneficiary_id" in x else 1
    status = x.get("transaction_status", pd.Series("SUCCESS", index=x.index)).astype(str).str.upper()
    x["is_failed"] = status.str.contains("FAIL|DECLIN").astype(int)
    return x

def score_transactions(df):
    x = engineer(df)
    amount = x["amount"].fillna(x["amount"].median() if x["amount"].notna().any() else 0)
    q1, q3 = amount.quantile(.25), amount.quantile(.75)
    iqr = max(q3-q1, 1)
    amount_signal = ((amount-(q3+1.5*iqr))/(3*iqr)).clip(0,1)
    velocity_signal = (x["sender_txn_count"] / max(x["sender_txn_count"].quantile(.95),1)).clip(0,1)
    failed_signal = x["is_failed"].astype(float)
    night_signal = x["hour"].isin([0,1,2,3,4]).astype(float)
    anomaly = (0.55*amount_signal + .25*velocity_signal + .12*failed_signal + .08*night_signal).clip(0,1)
    # Explicit heuristic fallback, not a trained model probability.
    risk = (100*(.65*anomaly + .20*velocity_signal + .15*failed_signal)).clip(0,100)
    out = df.copy()
    out["anomaly_score"] = anomaly.round(4)
    out["risk_score"] = risk.round(1)
    out["risk_level"] = pd.cut(risk, [-1,39,64,84,100], labels=["Low","Medium","High","Critical"]).astype(str)
    out["fraud_probability"] = np.nan
    out["risk_reasons"] = [
        "; ".join([r for flag,r in [(a>.45,"Unusually high amount"),(v>.7,"High sender activity"),(f==1,"Failed transaction"),(h==1,"Unusual overnight timing")] if flag]) or "No strong heuristic indicator"
        for a,v,f,h in zip(anomaly,velocity_signal,failed_signal,night_signal)
    ]
    return out

def train_models(df):
    if "fraud_label" not in df or df["fraud_label"].nunique() < 2:
        return {"available":False,"reason":"A binary fraud_label column with both classes is required."}
    x = engineer(df)
    y = pd.to_numeric(x["fraud_label"], errors="coerce")
    valid = y.notna()
    x,y = x.loc[valid], y.loc[valid].astype(int)
    if len(y)<40 or y.nunique()<2:
        return {"available":False,"reason":"At least 40 labelled rows and both classes are required."}
    X = x[FEATURES]
    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    prep = Pipeline([("impute",SimpleImputer(strategy="median")),("scale",StandardScaler())])
    models = {
      "Logistic Regression": Pipeline([("prep",prep),("model",LogisticRegression(class_weight="balanced",max_iter=500))]),
      "Random Forest": RandomForestClassifier(n_estimators=160,max_depth=12,class_weight="balanced",random_state=42,n_jobs=-1),
      "HistGradient Boosting": HistGradientBoostingClassifier(max_iter=120,random_state=42)
    }
    results, fitted = {}, {}
    for name, model in models.items():
        model.fit(X_train,y_train)
        pred = model.predict(X_test)
        proba = model.predict_proba(X_test)[:,1] if hasattr(model,"predict_proba") else pred.astype(float)
        results[name] = {
          "accuracy":float(accuracy_score(y_test,pred)),
          "precision":float(precision_score(y_test,pred,zero_division=0)),
          "recall":float(recall_score(y_test,pred,zero_division=0)),
          "f1":float(f1_score(y_test,pred,zero_division=0)),
          "roc_auc":float(roc_auc_score(y_test,proba)) if y_test.nunique()==2 else None,
          "pr_auc":float(average_precision_score(y_test,proba)),
          "confusion_matrix":confusion_matrix(y_test,pred).tolist()
        }
        fitted[name] = model
    return {"available":True,"results":results,"models":fitted,"test_rows":len(y_test),"features":FEATURES}
