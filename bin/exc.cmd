@echo off
rem Copyright 2026 Murat Ahmet Genc. Apache-2.0 WITH LLVM-exception.
rem Windows launcher for excession 0.1 (exc.cmd run / check / explain / hw).
setlocal
set "EXCESSION_ROOT=%~dp0.."
if defined PYTHONPATH (
    set "PYTHONPATH=%EXCESSION_ROOT%;%PYTHONPATH%"
) else (
    set "PYTHONPATH=%EXCESSION_ROOT%"
)
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 -m excession %*
    exit /b %errorlevel%
)
python -m excession %*
exit /b %errorlevel%
