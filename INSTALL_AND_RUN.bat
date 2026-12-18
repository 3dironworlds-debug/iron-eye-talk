@echo off
cd /d "%~dp0"
py -3.11 -m venv .venv || exit /b 1
.venv\Scripts\python.exe -m pip install -r requirements.txt || exit /b 2
.venv\Scripts\python.exe SELF_TEST.py || exit /b 3
.venv\Scripts\python.exe run.py
