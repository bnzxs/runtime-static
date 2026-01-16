# Anti-Idle Simulation Script

A human-like activity simulator designed to prevent computer systems from entering an "idle" state. It mimics real work behavior through randomized mouse movements, keystrokes, and application/IDE tab switching.

> [!WARNING]
> This tool is intended for personal use, such as preventing system timeouts during long-running tasks. Using automation to mislead employer monitoring software may violate company policies and carries professional risks.

## Features

### Core Simulation
- **Human-like Mouse Movement**: Moves the cursor to random positions with smooth, non-linear transitions using varied easing functions.
- **Subtle Keystrokes**: Presses non-destructive keys (`Shift`, `Ctrl`, `Alt`, arrow keys, `PageUp/Down`) at irregular intervals.
- **Randomized App Switching**: Periodically triggers `Alt+Tab` (Windows/Linux) or `Command+Tab` (macOS) to rotate through open windows.
- **IDE-Specific Tab Switching**: Mimics active development by cycling through open editor tabs (`Ctrl+Tab`, 1 or 2 times).
- **Enhanced Randomization**: Variable scroll speeds, occasional double-clicks, and random micro-pauses for more natural behavior.

### Control & Monitoring
- **⌨️ Pause/Resume Hotkey**: Press `F9` at any time to pause or resume the simulation without stopping the script.
- **🖥️ System Tray Integration**: Convenient system tray icon with menu for pause/resume, view statistics, and quit.
- **📊 Statistics Tracking**: Monitors all activities and displays comprehensive statistics including actions per minute.

### Intelligence
- **🎯 Window Awareness**: Detects active applications and only performs IDE tab switching when an IDE is actually active.
- **Focus Guard**: Automatically performs a "safe click" before IDE switching to ensure the editor has focus.
- **Cross-Platform Support**: Automatically detects and adjusts hotkeys for Windows, macOS, and Linux.
- **Configurable Intensity**: Easy-to-adjust intervals for all simulation activities.

## Prerequisites

- **Python 3.x**
- **PyAutoGUI**: For simulating mouse and keyboard input
- **pynput**: For global hotkey detection
- **pystray**: For system tray integration
- **Pillow**: For icon generation

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Jay-Dee0/anti_idle.git
   cd anti_idle
   ```

2. Initialize and activate virtual environment:
   ```bash
   # Create venv
   python3 -m venv venv

   # Activate venv (macOS/Linux)
   source venv/bin/activate

   # Activate venv (Windows)
   # venv\Scripts\activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### Foreground Mode (Traditional)

Run the script in the terminal:

```bash
python anti_idle.py
```

The script will run in the foreground. Press `Ctrl+C` to stop.

### Background Daemon Mode (Recommended)

Run the script in the background, allowing you to close the terminal:

**macOS/Linux:**
```bash
./start_daemon.sh
```

**Windows:**
```batch
start_daemon.bat
```

**Benefits:**
- ✅ Close the terminal - script keeps running
- ✅ System tray control - pause/resume, view stats, quit
- ✅ Automatic logging to `anti_idle.log`
- ✅ PID file management prevents duplicate instances

**To stop the daemon:**

**macOS/Linux:**
```bash
./stop_daemon.sh
```

**Windows:**
```batch
stop_daemon.bat
```

### Manual Daemon Mode

You can also start daemon mode manually:

**macOS/Linux:**
```bash
python anti_idle.py --daemon
```

**Windows:**
```batch
pythonw anti_idle.py --daemon
```

> **Note:** On Windows, use `pythonw.exe` instead of `python.exe` to run without a console window.

### Controls

- **Pause/Resume**: Press `F9` at any time to toggle pause/resume
- **View Statistics**: Right-click the system tray icon and select "View Statistics"
- **Emergency Stop**: Press `Ctrl+C` in the terminal at any time
- **Corner Failsafe**: Move the mouse cursor to any corner of the screen to trigger PyAutoGUI's built-in fail-safe

### System Tray

The script creates a system tray icon with the following menu options:
- **Pause/Resume**: Toggle the simulation on/off
- **View Statistics**: Display current session statistics in the console
- **Quit**: Stop the script and save statistics

### Statistics

The script tracks the following metrics:
- Session runtime
- Mouse movements
- Keystrokes pressed
- App switches performed
- IDE tab switches
- Scroll actions
- Double clicks
- Actions per minute

Statistics are automatically saved to `stats.json` when the script exits.

## Configuration

You can customize the behavior by editing the constants at the top of `anti_idle.py`:

### Activity Intervals
```python
MOVE_INTERVAL = (5, 15)       # Mouse moves every 5-15s
TYPING_INTERVAL = (30, 90)     # Keystrokes every 30-90s
TAB_SWITCH_INTERVAL = (30, 120) # Alt+Tab every 30-120s
IDE_TAB_SWITCH_INTERVAL = (30, 120) # IDE Tabs cycle every 30-120s
```

### Pause Hotkey
```python
PAUSE_HOTKEY = keyboard.Key.f9  # Change to any key from pynput.keyboard.Key
```

### IDE Detection
Add or remove IDE application names for window awareness:
```python
IDE_APPS = [
    'code', 'vscode', 'visual studio code',
    'pycharm', 'intellij', 'webstorm',
    'sublime', 'atom', 'vim', 'cursor',
    'antigravity',  # Antigravity IDE
    # Add your IDE here
]
```

## macOS Permissions

On macOS, you must grant **Accessibility** permissions to your Terminal or IDE in:
- `System Settings > Privacy & Security > Accessibility`

This is required for:
- Mouse and keyboard control (PyAutoGUI)
- Global hotkey detection (pynput)
- System tray integration (pystray)

## How It Works

1. **Initialization**: Starts hotkey listener and system tray icon
2. **Activity Loop**: Continuously checks timers for each activity type
3. **Window Awareness**: Before IDE actions, checks if an IDE is actually active
4. **Randomization**: Uses random intervals and varied parameters for natural behavior
5. **Pause Control**: Respects pause state from hotkey or scheduled breaks
6. **Statistics**: Tracks all actions and calculates metrics

## Troubleshooting

**Script doesn't respond to F9:**
- Ensure accessibility permissions are granted
- Check if another application is capturing the F9 key

**IDE tab switching happens in non-IDE apps:**
- Add your IDE's application name to the `IDE_APPS` list
- Check the console logs to see what window title is detected

**System tray icon doesn't appear:**
- On macOS, check the menu bar extras (may be hidden)
- Ensure `pystray` is properly installed

**Statistics not saving:**
- Check write permissions in the script directory
- Look for error messages in the console

## License

This project is open source and available for personal use.
