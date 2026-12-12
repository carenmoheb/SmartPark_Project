@echo off
setlocal
cd /d "%~dp0"
set "PY_CMD=py"
%PY_CMD% --version >nul 2>&1
if errorlevel 1 set "PY_CMD=python"
%PY_CMD% -m Frontend.app
if errorlevel 1 pause
