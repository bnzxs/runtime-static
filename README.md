# Anti-Idle Simulation Script

A human-like activity simulator designed to prevent computer systems from entering an "idle" state. It mimics real work behavior through randomized mouse movements, keystrokes, and application/IDE tab switching.

> [!WARNING]
> This tool is intended for personal use, such as preventing system timeouts during long-running tasks. Using automation to mislead employer monitoring software may violate company policies and carries professional risks.

## Features

- **Human-like Mouse Movement**: Moves the cursor to random positions with smooth, non-linear transitions.
- **Subtle Keystrokes**: Presses non-destructive keys (`Shift`, `Ctrl`, `Alt`) at irregular intervals.
- **Randomized App Switching**: Periodically triggers `Alt+Tab` (1 or 2 times) to rotate through open windows.
- **IDE-Specific Tab Switching**: Mimics active development by cycling through open editor tabs (`Ctrl+Tab`, 1 or 2 times).
- **Focus Guard**: Automatically performs a "safe click" before IDE switching to ensure the editor has focus.
- **Configurable Intensity**: Easy-to-adjust intervals for all simulation activities.

## Prerequisites

- **Python 3.x**
- **PyAutoGUI**: For simulating mouse and keyboard input.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/Jay-Dee0/anti_idle.git
   cd anti_idle
   ```

2. Install dependencies:
   ```bash
   pip install pyautogui
   ```

## Usage

Run the script using Python:

```bash
python anti_idle.py
```

### Safety & Failsafes
- **Emergency Stop**: Press `Ctrl+C` in the terminal at any time.
- **Corner Failsafe**: Move the mouse cursor to any corner of the screen to trigger PyAutoGUI's built-in fail-safe, which will immediately stop the script.

## Configuration

You can customize the intensity of the simulation by editing the constants at the top of `anti_idle.py`:

```python
MOVE_INTERVAL = (5, 15)       # Mouse moves every 5-15s
TYPING_INTERVAL = (30, 90)     # Keystrokes every 30-90s
TAB_SWITCH_INTERVAL = (30, 120) # Alt+Tab every 30-120s
IDE_TAB_SWITCH_INTERVAL = (30, 120) # IDE Tabs cycle every 30-120s
```
