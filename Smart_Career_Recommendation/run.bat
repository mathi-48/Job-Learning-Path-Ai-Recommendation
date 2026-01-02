@echo off
echo Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
echo Starting Streamlit application...
python -m streamlit run main_app.py
pause
