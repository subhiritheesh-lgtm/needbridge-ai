"""Train, compare, evaluate and save the NeedBridge text classifier."""
import sys
from pathlib import Path
import joblib
import pandas as pd
from sklearn.calibration import CalibratedClassifierCV
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline, make_union
from sklearn.svm import LinearSVC

ROOT = Path(__file__).resolve().parent.parent

# 1. Load data (built-in sentences plus your own) and clean it
files = ["dataset.csv", "my_sentences.csv"]
df = pd.concat([pd.read_csv(ROOT / "data" / f) for f in files]).dropna()
sys.path.insert(0, str(ROOT))
from backend.advice import EXAMPLES  # example sentences kept beside each guide
df = pd.concat([df, pd.DataFrame(EXAMPLES, columns=["text", "category"])])
df["text"] = df["text"].str.strip().str.lower()
df = df.drop_duplicates("text")

# 2. Keep 20% aside for the final test, with all categories balanced
X_train, X_test, y_train, y_test = train_test_split(
    df.text, df.category, test_size=0.2, stratify=df.category, random_state=42)

def build(classifier):
    # TF-IDF on words (meaning) and on characters (tolerates typos)
    features = make_union(
        TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True),
        TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True))
    return Pipeline([("tfidf", features), ("clf", classifier)])

# 3. Compare algorithms using cross-validation on training data only
models = {
    "Logistic Regression": LogisticRegression(C=10, max_iter=2000),
    "Linear SVM": CalibratedClassifierCV(LinearSVC(), cv=5),
}
cv = StratifiedKFold(5, shuffle=True, random_state=42)
scores = {}
for name, clf in models.items():
    scores[name] = cross_val_score(build(clf), X_train, y_train, cv=cv, scoring="f1_macro").mean()
    print(f"{name}: cross-validation F1 = {scores[name]:.3f}")
best = max(scores, key=scores.get)

# 4. Evaluate the winner once on the unseen test set
model = build(models[best]).fit(X_train, y_train)
pred = model.predict(X_test)
print(f"\nSelected: {best}\n")
print(classification_report(y_test, pred, digits=2))
print("Confusion matrix (rows = actual, columns = predicted)")
print(pd.DataFrame(confusion_matrix(y_test, pred, labels=model.classes_),
                   index=model.classes_, columns=[c[:6] for c in model.classes_]))

# 5. The scores above are the honest estimate. The saved model then learns from ALL sentences
model = build(models[best]).fit(df.text, df.category)
(ROOT / "models").mkdir(exist_ok=True)
joblib.dump(model, ROOT / "models" / "needbridge_model.joblib")
print(f"Saved a model trained on all {len(df)} sentences")
