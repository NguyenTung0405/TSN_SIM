@echo off
setlocal
title E-MIT web TEST 8771
cd /d "%~dp0"
set "EMIT_PYTHON=python"
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" set "EMIT_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
"%EMIT_PYTHON%" -B -m emit_site.server --port 8771
if errorlevel 1 pause
