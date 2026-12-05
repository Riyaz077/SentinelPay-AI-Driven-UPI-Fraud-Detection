import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"src"))
from sentinelpay.generator import generate_transactions
from sentinelpay.engine import score_transactions
from sentinelpay.ingestion import standardize,validation_report

def test_generator_and_score():
    df=generate_transactions(200,42)
    out=score_transactions(df)
    assert len(out)==200
    assert out.risk_score.between(0,100).all()

def test_mapping_and_validation():
    df=generate_transactions(100)
    clean,mapping=standardize(df)
    assert "amount" in clean
    assert validation_report(clean)["rows"]==100
