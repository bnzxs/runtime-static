# Anti-Richard Simulation Script

A human-like activity simulator designed to prevent computer systems from entering an "idle" state. It mimics real work behavior through randomized mouse movements, keystrokes, and application/IDE tab switching.

> [!WARNING]
> This tool is intended for personal use, such as preventing system timeouts during long-running tasks. Using automation to mislead employer monitoring software may violate company policies and carries professional risks.

## Features

- **Smart Auto-Pause**: Instantly detects your mouse movements or clicks and pauses the script for 60 seconds so you can work uninterrupted.
- **Human-like Mouse Movement**: Moves the cursor to random positions with smooth, non-linear transitions.
- **Subtle Keystrokes**: Presses non-destructive keys (`Shift`, `Ctrl`, `Alt`) at irregular intervals.
- **Randomized App Switching**: Periodically triggers `Alt+Tab` (Windows/Linux) or `Command+Tab` (macOS) to rotate through open windows.
- **IDE-Specific Tab Switching**: Mimics active development by cycling through open editor tabs (`Ctrl+Tab`, 1 or 2 times).
- **Focus Guard**: Automatically performs a "safe click" before IDE switching to ensure the editor has focus.
- **Cross-Platform Support**: Automatically detects and adjusts hotkeys for Windows, macOS, and Linux.
- **Configurable Intensity**: Easy-to-adjust intervals for all simulation activities.

## Prerequisites

- **Python 3.x**
- **PyAutoGUI**: For simulating mouse and keyboard input.

## Installation

### 1. Get the Code
Clone the repository to your local machine:
```bash
git clone https://github.com/Jay-Dee0/anti_idle.git
cd anti_idle
```

### 2. Set Up Environment
Run the following commands based on your operating system:

**macOS / Linux:**
```bash
# Create a virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate
```

**Windows:**
```powershell
# Create a virtual environment
python -m venv venv

# Activate it (PowerShell)
.\venv\Scripts\Activate.ps1

# Activate it (Command Prompt)
.\venv\Scripts\activate.bat

# Activate it (Git Bash)
source ./venv/Scripts/activate
```

### 3. Install Dependencies
Once your environment is active (you should see `(venv)` in your terminal prompt), install the required libraries:
```bash
pip install -r requirements.txt
```

## Usage

- **System Tray**: A green icon indicates the script is running. A gold icon indicates it is paused.
- **Global Hotkey**: Press **F9** anywhere to toggle between Pause and Resume.
- **Quit**: Right-click the system tray icon and select "Quit".

### 1. Easy Launch (Double-Click)

**Windows:**
Double-click `run_anti_richard.bat` in the project folder.
- The console window will **close immediately** to keep your workspace clean.
- Check the **System Tray** for the green "Anti-Richard" icon.

**macOS / Linux:**
Run the shell script in your terminal:
```bash
./run_anti_richard.sh
```
*(Note: You may need to make it executable first: `chmod +x run_anti_richard.sh`)*

### 2. Manual Launch (Terminal)

```bash
python anti_richard.py
```
- *macOS Note*: You may need to grant Accessibility permissions to your Terminal in System Settings.

## Safety & Failsafes
- **F9 Hotkey**: Quickly pause the script if you need to take control.
- **Corner Failsafe**: Move the mouse cursor to any corner of the screen to trigger PyAutoGUI's built-in fail-safe (if enabled).

## Configuration

You can customize the intensity of the simulation by editing the constants at the top of `anti_richard.py`:

```python
MOVE_INTERVAL = (5, 15)       # Mouse moves every 5-15s
MOVE_DURATION_RANGE = (0.5, 3.0) # Seconds for mouse movement to complete
TYPING_INTERVAL = (30, 90)     # Keystrokes every 30-90s
TAB_SWITCH_INTERVAL = (30, 120) # Alt+Tab every 30-120s
IDE_TAB_SWITCH_INTERVAL = (30, 120) # IDE Tabs cycle every 30-120s
```
