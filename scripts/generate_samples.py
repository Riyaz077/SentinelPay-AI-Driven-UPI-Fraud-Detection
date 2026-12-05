import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from sentinelpay.generator import generate_transactions
df=generate_transactions(5000,42)
out=ROOT/"data/sample"
df.to_csv(out/"sentinelpay_sample.csv",index=False)
df.to_excel(out/"sentinelpay_sample.xlsx",index=False)
df.to_json(out/"sentinelpay_sample.json",orient="records",date_format="iso",indent=2)
print(f"Wrote sample files to {out}")
