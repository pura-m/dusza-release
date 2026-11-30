@echo off
setlocal
cd /d "%~dp0"
if errorlevel 1 exit /b 1
call run.bat examples\input_large_mine.txt output_round2.txt
exit /b %errorlevel%
