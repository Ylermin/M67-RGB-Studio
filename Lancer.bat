@echo off
cd /d "%~dp0"
if exist "dist\M67-RGB-Studio-Next\M67-RGB-Studio-Next.exe" (
 start "" "dist\M67-RGB-Studio-Next\M67-RGB-Studio-Next.exe"
 exit /b
)
if not exist ".venv\Scripts\python.exe" (
 py -3.13 -m venv .venv
 if errorlevel 1 goto failed
 ".venv\Scripts\python.exe" -m pip install -r requirements.txt
 if errorlevel 1 goto failed
)
".venv\Scripts\python.exe" main.py
if errorlevel 1 goto failed
exit /b
:failed
echo Installation or startup failed. Python 3.13 and Microsoft WebView2 Runtime are required.
pause
exit /b 1
