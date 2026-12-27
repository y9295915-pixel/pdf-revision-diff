@echo off
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
    ".venv\Scripts\python.exe" diff.py
) else (
    python diff.py
)
if errorlevel 1 pause
