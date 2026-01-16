@echo off
REM Anti-Idle Daemon Stopper for Windows

cd /d "%~dp0"

REM Check if PID file exists
if not exist anti_idle.pid (
    echo Anti-Idle is not running (no PID file found^)
    exit /b 0
)

REM Read PID
set /p PID=<anti_idle.pid

REM Check if process is running
tasklist /FI "PID eq %PID%" 2>NUL | find /I /N "python">NUL
if not "%ERRORLEVEL%"=="0" (
    echo Process %PID% is not running (removing stale PID file^)
    del anti_idle.pid
    exit /b 0
)

REM Stop the process
echo Stopping Anti-Idle (PID: %PID%^)...
taskkill /PID %PID% /T >NUL 2>&1

REM Wait for process to stop
for /L %%i in (1,1,10) do (
    tasklist /FI "PID eq %PID%" 2>NUL | find /I /N "python">NUL
    if not "%ERRORLEVEL%"=="0" (
        echo [92m√[0m Anti-Idle stopped successfully
        del anti_idle.pid
        exit /b 0
    )
    timeout /t 1 /nobreak >NUL
)

REM Force kill if still running
tasklist /FI "PID eq %PID%" 2>NUL | find /I /N "python">NUL
if "%ERRORLEVEL%"=="0" (
    echo Process did not stop gracefully, forcing...
    taskkill /F /PID %PID% /T >NUL 2>&1
    timeout /t 1 /nobreak >NUL
    tasklist /FI "PID eq %PID%" 2>NUL | find /I /N "python">NUL
    if not "%ERRORLEVEL%"=="0" (
        echo [92m√[0m Anti-Idle force stopped
        del anti_idle.pid
    ) else (
        echo [91m×[0m Failed to stop Anti-Idle
        exit /b 1
    )
)
