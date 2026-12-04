@echo off
cd /d "%~dp0"
echo Starting Multilingual College Helpdesk Desktop App (please wait 3-5 seconds)...
python desktop_app.py
if errorlevel 1 (
    echo Could not start app. Please check Python installation.
    pause
)
