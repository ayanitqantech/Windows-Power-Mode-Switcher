@echo off
setlocal
cd /d "%~dp0"
title Windows Power Mode Switcher
where py >nul 2>nul
if %errorlevel%==0 (
    py -3 "%~dp0power_mode.py" --ui
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        python "%~dp0power_mode.py" --ui
    ) else (
        echo Python 3 was not found. Install Python 3.9 or later.
        pause
        exit /b 1
    )
)
endlocal
