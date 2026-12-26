@echo off
setlocal
cd /d "%~dp0"
set "DATABASE_URL="
set "DEBUG=true"
set "ALLOWED_HOSTS=127.0.0.1,localhost,testserver"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
set "PY=.venv\Scripts\python.exe"
"%PY%" -m pip install -r requirements.txt || goto failed
"%PY%" manage.py migrate --noinput || goto failed
if not exist ".venv\sample-ready" (
  "%PY%" manage.py seed_demo || goto failed
  echo ready>".venv\sample-ready"
)
echo Open http://127.0.0.1:8000/
"%PY%" manage.py runserver 127.0.0.1:8000
exit /b
:failed
echo Setup failed. Check Python and your internet connection.
pause
exit /b 1
