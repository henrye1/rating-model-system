@echo off
title Rating Model System
cd /d "C:\Users\APR\rating-model-system"

echo.
echo ===================================================
echo    RATING MODEL OPTIMIZATION SYSTEM
echo ===================================================
echo.
echo Current folder: %CD%
echo.

echo Checking Python...
python --version
echo.

echo Starting API server...
echo (This window will show API logs)
echo.
echo Once started, open these URLs in your browser:
echo    API:       http://127.0.0.1:8000/docs
echo    Dashboard: http://localhost:8501
echo.
echo To start the Dashboard, open a NEW terminal and run:
echo    cd C:\Users\APR\rating-model-system
echo    python -m streamlit run app.py
echo.
echo ===================================================
echo.

python -m uvicorn production_system:app --host 127.0.0.1 --port 8000 --reload

echo.
echo If you see an error above, press any key to close...
pause
