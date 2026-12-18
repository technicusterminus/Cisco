@echo off
cd /d "%~dp0"
python Labs-Quelle\encor_hub.py
if errorlevel 1 pause
