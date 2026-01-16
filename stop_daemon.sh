#!/bin/bash
# Anti-Idle Daemon Stopper for macOS/Linux

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Check if PID file exists
if [ ! -f "anti_idle.pid" ]; then
    echo "Anti-Idle is not running (no PID file found)"
    exit 0
fi

# Read PID
PID=$(cat anti_idle.pid)

# Check if process is running
if ! ps -p $PID > /dev/null 2>&1; then
    echo "Process $PID is not running (removing stale PID file)"
    rm -f anti_idle.pid
    exit 0
fi

# Stop the process
echo "Stopping Anti-Idle (PID: $PID)..."
kill $PID

# Wait for process to stop
for i in {1..10}; do
    if ! ps -p $PID > /dev/null 2>&1; then
        echo "✓ Anti-Idle stopped successfully"
        rm -f anti_idle.pid
        exit 0
    fi
    sleep 1
done

# Force kill if still running
if ps -p $PID > /dev/null 2>&1; then
    echo "Process did not stop gracefully, forcing..."
    kill -9 $PID
    sleep 1
    if ! ps -p $PID > /dev/null 2>&1; then
        echo "✓ Anti-Idle force stopped"
        rm -f anti_idle.pid
    else
        echo "✗ Failed to stop Anti-Idle"
        exit 1
    fi
fi
