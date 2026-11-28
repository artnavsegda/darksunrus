@echo off
cd /d "%~dp0"
py install.py --gui
if errorlevel 1 pause
