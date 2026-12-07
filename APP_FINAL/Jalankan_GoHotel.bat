@echo off
start "" cmd /c "timeout /t 2 >nul && start http://127.0.0.1:5000"
python web_app.py
pause