@echo off
:: 1. Find where Anaconda is installed automatically
for /f "tokens=*" %%i in ('where conda') do set CONDA_PATH=%%i
:: Remove the \condabin\conda.bat part to get the root
set ANACONDA_ROOT=%CONDA_PATH:\condabin\conda.bat=%

echo 🔍 Found Anaconda at: %ANACONDA_ROOT%

:: 2. Kill old processes
taskkill /F /IM python.exe /T >nul 2>&1

:: 3. Start Backend
echo 🛠️ Starting Backend...
start "Backend" cmd /k "call %ANACONDA_ROOT%\Scripts\activate.bat %ANACONDA_ROOT% && conda activate base && python -m uvicorn production_system:app --reload"

:: 4. Wait
timeout /t 5

:: 5. Start Frontend
echo 💻 Starting Frontend...
start "Frontend" cmd /k "call %ANACONDA_ROOT%\Scripts\activate.bat %ANACONDA_ROOT% && conda activate base && python -m streamlit run app.py"

pause