@echo off
setlocal
title E-MIT TSN live
cd /d "%~dp0"
set "EMIT_PYTHON=python"
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" set "EMIT_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
"%EMIT_PYTHON%" -B -m tsn_live.server --open %*
if errorlevel 1 pause
