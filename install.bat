@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 exit /b 1
set "install_exit=0"

if exist ".venv\Scripts\python.exe" goto install_dependencies

py -3 -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 (
    set "install_python=py -3"
    goto create_environment
)
python -c "import sys; sys.exit(sys.version_info < (3, 11))" >nul 2>&1
if not errorlevel 1 (
    set "install_python=python"
    goto create_environment
)
echo Hiba: Python 3.11 vagy ujabb verzio szukseges.
echo Telepitsd a Pythont a python.org oldalrol, majd futtasd ujra ezt a fajlt.
set "install_exit=1"
goto finish

:create_environment
echo Virtualis kornyezet letrehozasa...
%install_python% -m venv ".venv"
if errorlevel 1 goto failed

:install_dependencies
".venv\Scripts\python.exe" -c "import sys; sys.exit(sys.version_info < (3, 11))"
if errorlevel 1 (
    echo Hiba: a meglevo .venv nem hasznalhato. Python 3.11 vagy ujabb szukseges.
    set "install_exit=1"
    goto finish
)
echo Fuggosegek telepitese: PySide6, pytest, PyInstaller...
".venv\Scripts\python.exe" -m pip install -r "requirements-dev.txt"
if errorlevel 1 goto failed
echo.
echo A telepites sikeres. A program a run.bat fajllal indithato.
goto finish

:failed
echo.
echo A telepites sikertelen. Lasd a fenti hibauzenetet.
set "install_exit=1"

:finish
if /i not "%~1"=="--no-pause" pause
exit /b %install_exit%
