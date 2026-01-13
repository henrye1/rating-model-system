@echo off
:: Batch file to run the PowerShell script that creates desktop shortcuts

title Create Desktop Shortcuts

echo ========================================
echo Creating Desktop Shortcuts
echo ========================================
echo.
echo This will create two shortcuts on your desktop:
echo   1. Rating Model API
echo   2. Rating Model Dashboard
echo.
echo Press any key to continue...
pause >nul

:: Run the PowerShell script
powershell -ExecutionPolicy Bypass -File "%~dp0Create_Desktop_Shortcuts.ps1"

if errorlevel 1 (
    echo.
    echo ========================================
    echo ERROR: Failed to create shortcuts
    echo ========================================
    echo.
    echo Please try creating shortcuts manually:
    echo 1. Right-click Start_API.bat
    echo 2. Select "Send to" - "Desktop (create shortcut)"
    echo 3. Repeat for Start_UI.bat
    echo.
    pause
    exit /b 1
)

exit /b 0
