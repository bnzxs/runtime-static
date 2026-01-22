#!/bin/bash


# Ensure we are in the script's directory
cd "$(dirname "$0")" || exit

# Check if venv exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found. Please run installation steps first."
    exit 1
fi

# Activate venv and run script in background
source venv/bin/activate
nohup python -u runtime_static_mac.py >> runtime.log 2>&1 &
echo "Runtime Static started in background. Logs: runtime.log"
echo "PID: $!"
