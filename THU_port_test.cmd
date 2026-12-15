@echo off
setlocal
cd /d "%~dp0"
set "EMIT_PYTHON=python"
if exist "%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" set "EMIT_PYTHON=%USERPROFILE%\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"
"%EMIT_PYTHON%" -B THU_port_test.py > THU_port_test.log 2>&1
exit
