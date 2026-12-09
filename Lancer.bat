@echo off
cd /d "%~dp0"
if not exist "dist\M67-RGB-Studio\M67-RGB-Studio.exe" (
  powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0build.ps1"
  if errorlevel 1 goto failed
)
start "" "dist\M67-RGB-Studio\M67-RGB-Studio.exe"
exit /b
:failed
echo Build failed. Python 3.13 and Microsoft WebView2 Runtime are required.
pause
exit /b 1
