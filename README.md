# Anti-Richard Simulation Script

A human-like activity simulator designed to prevent computer systems from entering an "idle" state. It mimics real work behavior through randomized mouse movements, keystrokes, and application/IDE tab switching.

> [!WARNING]
> This tool is intended for personal use, such as preventing system timeouts during long-running tasks. Using automation to mislead employer monitoring software may violate company policies and carries professional risks.

## Features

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

### Running from Source

```bash
python anti_richard.py
```

- **System Tray**: A green icon indicates the script is running. A yellow icon indicates it is paused.
- **Global Hotkey**: Press **F9** anywhere to toggle between Pause and Resume.
- **Quit**: Right-click the system tray icon and select "Quit".

### Building an Executable

You can package the script into a standalone application using `pyinstaller`.

> [!IMPORTANT]
> **Executables are OS-specific**: You cannot run the Windows `.exe` on macOS, or the macOS app on Windows. You must run the build command below **on the specific operating system** you want to use.

**Windows:**
```powershell
pyinstaller --onefile --noconsole --name "AntiRichard" anti_richard.py
```
- The executable will be available in the `dist/` folder as `AntiRichard.exe`.

**macOS:**
```bash
pyinstaller --onefile --noconsole --name "AntiRichard" anti_richard.py
```
- The executable will be available in the `dist/` folder.
- *Note*: You may need to grant Accessibility permissions to the generated app in System Settings.

### Safety & Failsafes
- **F9 Hotkey**: Quickly pause the script if you need to take control.
- **Corner Failsafe**: Move the mouse cursor to any corner of the screen to trigger PyAutoGUI's built-in fail-safe (if enabled).

You can customize the intensity of the simulation by editing the constants at the top of `anti_richard.py`:

```python
MOVE_INTERVAL = (5, 15)       # Mouse moves every 5-15s
MOVE_DURATION_RANGE = (0.5, 3.0) # Seconds for mouse movement to complete
TYPING_INTERVAL = (30, 90)     # Keystrokes every 30-90s
TAB_SWITCH_INTERVAL = (30, 120) # Alt+Tab every 30-120s
IDE_TAB_SWITCH_INTERVAL = (30, 120) # IDE Tabs cycle every 30-120s
```
