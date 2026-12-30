@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" goto deps
py -3.12 -m venv .venv
if errorlevel 1 goto needpy
:deps
".venv\Scripts\python.exe" -c "import numpy,mujoco,PySide6;assert mujoco.__version__=='4.2.0'" >nul 2>&1
if not errorlevel 1 goto run
echo Installing required packages for first use ...
".venv\Scripts\python.exe" -m pip install --only-binary=:all: -r requirements.txt
if errorlevel 1 goto fail
:run
".venv\Scripts\python.exe" -c "from setup_lab import *; files=json.loads((base/'models_lab.json').read_text()); list(ThreadPoolExecutor(4).map(get,[(k,v) for k,v in files.items() if k.startswith('booster_t1/')]))"
if errorlevel 1 goto fail
".venv\Scripts\python.exe" walk_first_live.py
goto end
:needpy
echo Install Python 3.12 x64 including the py launcher. Reopen Command Prompt and run WALKFIRST.cmd.
echo You can use winget install -e --id Python.Python.3.12
goto fail
:end
if not errorlevel 1 exit /b 0
:fail
echo Please check the error above.
pause
exit /b 1

