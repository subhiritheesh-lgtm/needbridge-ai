"""Try the saved model on any sentence: python ml/predict.py "your problem" """
import sys
from pathlib import Path
import joblib

model = joblib.load(Path(__file__).resolve().parent.parent / "models" / "needbridge_model.joblib")
for text in sys.argv[1:]:
    probs = model.predict_proba([text])[0]
    i = probs.argmax()
    print(f"{model.classes_[i]:<20} {probs[i]:.2f}  {text}")
