@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
    py -3.12 -m venv .venv
    if errorlevel 1 goto fail
)
set "PY=.venv\Scripts\python.exe"
if not exist ".venv\setup-v2.ok" (
    "%PY%" -m pip install -r requirements.txt
    if errorlevel 1 goto fail
    echo ready>".venv\setup-v2.ok"
)
"%PY%" -m streamlit run Chatbot.py --server.address 127.0.0.1
if errorlevel 1 goto fail
exit /b 0
:fail
echo Check the error above. Install Python 3.12 with the Python launcher and retry.
pause
exit /b 1
