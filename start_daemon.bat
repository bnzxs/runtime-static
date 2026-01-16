@echo off
REM Anti-Idle Daemon Launcher for Windows

cd /d "%~dp0"

REM Check if already running
if exist anti_idle.pid (
    set /p PID=<anti_idle.pid
    tasklist /FI "PID eq %PID%" 2>NUL | find /I /N "python">NUL
    if "%ERRORLEVEL%"=="0" (
        echo Anti-Idle is already running (PID: %PID%^)
        echo Use stop_daemon.bat to stop it first
        exit /b 1
    ) else (
        echo Removing stale PID file...
        del anti_idle.pid
    )
)

REM Check for virtual environment
if not exist "venv\" (
    echo Error: Virtual environment not found
    echo Please run: python -m venv venv
    echo Then activate and install: venv\Scripts\activate ^&^& pip install -r requirements.txt
    exit /b 1
)

REM Start daemon using pythonw.exe (no console window)
echo Starting Anti-Idle in daemon mode...
start /B venv\Scripts\pythonw.exe anti_idle.py --daemon

REM Give it a moment to start
timeout /t 2 /nobreak >NUL

REM Check if it started successfully
if exist anti_idle.pid (
    set /p PID=<anti_idle.pid
    echo [92m√[0m Anti-Idle started successfully (PID: %PID%^)
    echo   - System tray icon should appear in taskbar
    echo   - Logs are written to: anti_idle.log
    echo   - Use stop_daemon.bat to stop
) else (
    echo [91m×[0m Failed to start Anti-Idle
    echo   Check anti_idle.log for errors
    exit /b 1
)
