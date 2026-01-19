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
nohup python -u anti_richard_mac.py >> anti_richard.log 2>&1 &
echo "Anti-Richard started in background. Logs: anti_richard.log"
echo "PID: $!"
