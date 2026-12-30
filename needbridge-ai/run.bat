@echo off
cd /d "%~dp0"
pip install -r requirements.txt
python ml/train_model.py
start http://127.0.0.1:5000
python backend/app.py
pause
