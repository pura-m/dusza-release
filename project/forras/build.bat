@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3 -m venv .venv
    if errorlevel 1 exit /b 1
)
".venv\Scripts\python.exe" -m pip install -r requirements-dev.txt
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m pytest -q
if errorlevel 1 exit /b 1
".venv\Scripts\python.exe" -m PyInstaller --noconfirm --clean --onefile --console --name robot --add-data "gui/styles.qss;gui" --add-data "gui/assets;gui/assets" --add-data "examples;examples" main.py
if errorlevel 1 exit /b 1
echo Elkeszult: dist\robot.exe
exit /b 0
