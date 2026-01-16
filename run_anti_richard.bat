@echo off
REM Check if venv exists
if not exist "venv\Scripts\activate.bat" (
    echo Virtual environment not found. Please run installation steps first.
    pause
    exit /b
)

REM Activate venv and run script
call venv\Scripts\activate.bat
start "" pythonw anti_richard.py
exit
