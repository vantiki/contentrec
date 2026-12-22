@echo off
cd /d "%~dp0"
if not exist .venv\Scripts\python.exe (
    py -m venv .venv || goto error
)
.venv\Scripts\python.exe -m pip install -r requirements.txt || goto error
.venv\Scripts\python.exe manage.py migrate || goto error
.venv\Scripts\python.exe manage.py seed_demo || goto error
.venv\Scripts\python.exe manage.py setup_admin || goto error
.venv\Scripts\python.exe manage.py runserver
exit /b
:error
echo Setup failed. See README.md.
pause
exit /b 1
