@echo off
setlocal
cd /d "%~dp0"
title Windows Power Mode Switcher

where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0power_mode.py"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        python "%~dp0power_mode.py"
    ) else (
        echo Python 3 was not found. Install Python 3 or run power_mode.py with Python.
        pause
        exit /b 1
    )
)

pause
endlocal
