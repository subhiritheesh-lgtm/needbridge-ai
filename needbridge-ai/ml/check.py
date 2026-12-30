"""Check the saved model, using the same rule as the website: python ml/check.py"""
from pathlib import Path
import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
model = joblib.load(ROOT / "models" / "needbridge_model.joblib")
for name in ["dataset.csv", "my_sentences.csv", "unseen_test.csv"]:
    df = pd.read_csv(ROOT / "data" / name).dropna()
    if df.empty:
        continue
    probs = model.predict_proba(df.text.str.strip())
    pred = model.classes_[probs.argmax(1)]
    pred[probs.max(1) < 0.35] = "unsure"
    wrong = df[pred != df.category]
    print(f"{name}: {len(df) - len(wrong)} of {len(df)} correct")
    for text, actual, got in zip(wrong.text, wrong.category, pred[pred != df.category]):
        print(f"   {text!r}: expected {actual}, got {got}")
