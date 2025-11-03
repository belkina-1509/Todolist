@echo off
title Reminder App for Windows 11

echo ========================================
echo    Reminder App for Windows 11
echo ========================================
echo.

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Install Python 3.7+ from https://python.org
    echo.
    pause
    exit /b 1
)

echo Checking files...
if not exist "main.py" (
    echo ERROR: main.py not found!
    pause
    exit /b 1
)

if not exist "reminder_app.py" (
    echo ERROR: reminder_app.py not found!
    pause
    exit /b 1
)

if not exist "database.py" (
    echo ERROR: database.py not found!
    pause
    exit /b 1
)

if not exist "notifications.py" (
    echo ERROR: notifications.py not found!
    pause
    exit /b 1
)

echo Checking dependencies...
python -c "from plyer import notification" >nul 2>&1
if errorlevel 1 (
    echo.
    echo WARNING: plyer library not installed!
    echo Installing plyer...
    pip install plyer
    if errorlevel 1 (
        echo ERROR: Failed to install plyer!
        echo Try installing manually: pip install plyer
        echo.
        pause
        exit /b 1 on Windows systems, the user is having trouble with bat files not working. I need to create a simple, working bat file that will launch the Python application properly. Let me create a new, simplified bat file that should work without encoding issues.

1
    )
    echo plyer installed successfully!
)

echo.
echo Starting application...
echo.

REM Launch the application
python main.py

REM If application ended with error
if errorlevel 1 (
    echo.
    echo Application ended with error.
    echo.
    pause
)

echo.
echo Application closed.
pause