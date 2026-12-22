@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
    python Tools\play.py
) else (
    py -3 Tools\play.py
)
if errorlevel 1 pause
