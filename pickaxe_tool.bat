@echo off
setlocal
cd /d "%~dp0"
if exist "dist\robot.exe" (
    "dist\robot.exe" --pickaxe-editor
) else if exist "robot.exe" (
    "robot.exe" --pickaxe-editor
) else if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" main.py --pickaxe-editor
) else (
    py -3 main.py --pickaxe-editor
)
