@echo off
echo Starting University Operations Intelligence Platform...
python -m pip install -r requirements.txt
python -m streamlit run app.py
pause
