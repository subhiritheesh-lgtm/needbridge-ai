# NeedBridge AI
Classifies everyday problems into six categories and suggests next steps.

**Stack:** HTML/CSS/JS, Flask, scikit-learn (TF-IDF + Logistic Regression or SVM), SQLite.

**Run:** double-click `run.bat`, or `pip install -r requirements.txt`, `python ml/train_model.py`, `python backend/app.py`.

**Flow:** browser → Flask API (session login) → ML model → guidance text → SQLite.

**API:** `POST /api/register`, `/api/login`, `/api/logout`; `GET /api/me`; `POST /analyze` `{"text": "..."}`; `GET`/`DELETE /history`.

**Data:** `data/dataset.csv` (training), `data/my_sentences.csv` (your own), `data/unseen_test.csv` (never used for training).

**Limits:** small dataset; suggestions are general guidance.
