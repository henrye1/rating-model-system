# PowerShell Script to Create Desktop Shortcuts for Rating Model System
# Run this script to automatically create shortcuts on your desktop

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Creating Desktop Shortcuts" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get the directory where this script is located
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$DesktopPath = [Environment]::GetFolderPath("Desktop")

# Create WScript Shell object for creating shortcuts
$WScriptShell = New-Object -ComObject WScript.Shell

# Shortcut 1: API Server
$ApiShortcutPath = Join-Path $DesktopPath "Rating Model API.lnk"
$ApiTargetPath = Join-Path $ScriptDir "Start_API.bat"

if (Test-Path $ApiTargetPath) {
    $ApiShortcut = $WScriptShell.CreateShortcut($ApiShortcutPath)
    $ApiShortcut.TargetPath = $ApiTargetPath
    $ApiShortcut.WorkingDirectory = $ScriptDir
    $ApiShortcut.Description = "Start Rating Model API Server"
    $ApiShortcut.IconLocation = "%SystemRoot%\System32\SHELL32.dll,165"
    $ApiShortcut.Save()

    Write-Host "[OK] Created: Rating Model API.lnk" -ForegroundColor Green
    Write-Host "     Location: $DesktopPath" -ForegroundColor Gray
} else {
    Write-Host "[ERROR] Start_API.bat not found!" -ForegroundColor Red
    Write-Host "        Expected at: $ApiTargetPath" -ForegroundColor Gray
}

Write-Host ""

# Shortcut 2: UI Dashboard
$UiShortcutPath = Join-Path $DesktopPath "Rating Model Dashboard.lnk"
$UiTargetPath = Join-Path $ScriptDir "Start_UI.bat"

if (Test-Path $UiTargetPath) {
    $UiShortcut = $WScriptShell.CreateShortcut($UiShortcutPath)
    $UiShortcut.TargetPath = $UiTargetPath
    $UiShortcut.WorkingDirectory = $ScriptDir
    $UiShortcut.Description = "Start Rating Model Dashboard"
    $UiShortcut.IconLocation = "%SystemRoot%\System32\SHELL32.dll,174"
    $UiShortcut.Save()

    Write-Host "[OK] Created: Rating Model Dashboard.lnk" -ForegroundColor Green
    Write-Host "     Location: $DesktopPath" -ForegroundColor Gray
} else {
    Write-Host "[ERROR] Start_UI.bat not found!" -ForegroundColor Red
    Write-Host "        Expected at: $UiTargetPath" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "USAGE INSTRUCTIONS" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Double-click 'Rating Model API' to start the backend" -ForegroundColor Yellow
Write-Host "   Wait 5-10 seconds for it to fully start" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Double-click 'Rating Model Dashboard' to start the UI" -ForegroundColor Yellow
Write-Host "   The dashboard will open in your browser" -ForegroundColor Gray
Write-Host ""
Write-Host "3. To stop: Press CTRL+C or close the windows" -ForegroundColor Yellow
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Clean up COM object
[System.Runtime.Interopservices.Marshal]::ReleaseComObject($WScriptShell) | Out-Null

Write-Host "Press any key to exit..." -ForegroundColor Gray
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
