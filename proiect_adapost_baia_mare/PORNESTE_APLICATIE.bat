@echo off
cd /d "%~dp0"
start /min "" py app.py
timeout /t 2 /nobreak >nul
start chrome "http://127.0.0.1:5000"