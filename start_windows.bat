@echo off
setlocal
cd /d "%~dp0"
py -3 -m venv .venv
if errorlevel 1 exit /b 1
call .venv\Scripts\activate.bat
python -m pip install -r requirements.txt
if errorlevel 1 exit /b 1
python scripts\generate_sites.py
if errorlevel 1 exit /b 1
if not exist ip\output\sample.mp4 python scripts\generate_ip_sample.py
python run.py --host 127.0.0.1 --port 8000
