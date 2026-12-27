@echo off
cd /d "%~dp0"
python diff.py
if errorlevel 1 pause
