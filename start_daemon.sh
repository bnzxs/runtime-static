#!/bin/bash
# Anti-Idle Daemon Launcher for macOS/Linux

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if already running
if [ -f "anti_idle.pid" ]; then
    PID=$(cat anti_idle.pid)
    if ps -p $PID > /dev/null 2>&1; then
        echo "Anti-Idle is already running (PID: $PID)"
        echo "Use ./stop_daemon.sh to stop it first"
        exit 1
    else
        echo "Removing stale PID file..."
        rm -f anti_idle.pid
    fi
fi

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Error: Virtual environment not found"
    echo "Please run: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt"
    exit 1
fi

# Start daemon
echo "Starting Anti-Idle in daemon mode..."
python anti_idle.py --daemon

# Give it a moment to start
sleep 2

# Check if it started successfully
if [ -f "anti_idle.pid" ]; then
    PID=$(cat anti_idle.pid)
    echo "✓ Anti-Idle started successfully (PID: $PID)"
    echo "  - System tray icon should appear in menu bar"
    echo "  - Logs are written to: anti_idle.log"
    echo "  - Use ./stop_daemon.sh to stop"
else
    echo "✗ Failed to start Anti-Idle"
    echo "  Check anti_idle.log for errors"
    exit 1
fi
