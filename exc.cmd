@echo off
rem Copyright 2026 Murat A. Genc. Apache-2.0.
rem Windows launcher for Excession 0.1 (exc.cmd run / check / explain / hw).
setlocal
set "EXC_ROOT=%~dp0"
if "%EXC_ROOT:~-1%"=="\" set "EXC_ROOT=%EXC_ROOT:~0,-1%"
if defined PYTHONPATH (
    set "PYTHONPATH=%EXC_ROOT%;%PYTHONPATH%"
) else (
    set "PYTHONPATH=%EXC_ROOT%"
)
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -m excession %*
    exit /b %errorlevel%
)
python -m excession %*
exit /b %errorlevel%
