import pyautogui
import random
import time
import sys
import threading
import json
import os
import argparse
import atexit
import logging
from datetime import datetime
from pathlib import Path
from pynput import keyboard
from pystray import Icon, Menu, MenuItem
from PIL import Image, ImageDraw

# System Configuration
IS_MAC = sys.platform == 'darwin'
APP_SWITCH_KEY = 'command' if IS_MAC else 'alt'
IDE_TAB_KEY = 'ctrl'  # Remains same for most IDEs on both platforms

# Interval Configuration
MOVE_INTERVAL = (5, 15)  # Seconds between mouse movements
TYPING_INTERVAL = (30, 90)  # Seconds between keystrokes
TAB_SWITCH_INTERVAL = (30, 120)  # Seconds between App Switch
IDE_TAB_SWITCH_INTERVAL = (30, 120)  # Seconds between internal IDE tab switches

# Pause/Resume Configuration
PAUSE_HOTKEY = keyboard.Key.f9  # F9 to pause/resume

# Window Awareness - IDE Application Names
IDE_APPS = [
    'code', 'vscode', 'visual studio code',
    'pycharm', 'intellij', 'webstorm', 'phpstorm',
    'sublime', 'atom', 'vim', 'emacs', 'neovim',
    'eclipse', 'netbeans', 'android studio',
    'xcode', 'cursor', 'antigravity'
]

# File paths
SCRIPT_DIR = Path(__file__).parent
STATS_FILE = SCRIPT_DIR / 'stats.json'
PID_FILE = SCRIPT_DIR / 'anti_idle.pid'
LOG_FILE = SCRIPT_DIR / 'anti_idle.log'

# Global state
paused = False
paused_lock = threading.Lock()
daemon_mode = False
logger = None
stats = {
    'session_start': None,
    'total_runtime': 0,
    'mouse_moves': 0,
    'keystrokes': 0,
    'app_switches': 0,
    'ide_tab_switches': 0,
    'scrolls': 0,
    'double_clicks': 0,
}

def setup_logging(daemon=False):
    """Setup logging to console and/or file."""
    global logger
    logger = logging.getLogger('anti_idle')
    logger.setLevel(logging.INFO)

    # Clear any existing handlers
    logger.handlers.clear()

    formatter = logging.Formatter('[%(asctime)s] %(message)s', datefmt='%H:%M:%S')

    if daemon:
        # File logging for daemon mode
        file_handler = logging.FileHandler(LOG_FILE)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    else:
        # Console logging for foreground mode
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

def log(message):
    """Log a message with status prefix."""
    status = "[PAUSED]" if paused else "[ACTIVE]"
    full_message = f"{status} {message}"
    if logger:
        logger.info(full_message)
    else:
        # Fallback if logger not initialized
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {full_message}")

def get_random_pos():
    width, height = pyautogui.size()
    return random.randint(100, width - 100), random.randint(100, height - 100)

def hotkey_with_delay(*keys, delay=0.1):
    """Simulates a hotkey with a delay between key down and key up."""
    for key in keys:
        pyautogui.keyDown(key)
        time.sleep(delay)
    for key in reversed(keys):
        pyautogui.keyUp(key)
        time.sleep(delay)

def safe_click_to_focus():
    """Clicks a safe spot to ensure the main window has focus."""
    width, height = pyautogui.size()
    # Click near the middle-right to avoid most sidebars and menus
    x, y = int(width * 0.7), int(height * 0.5)
    log(f"Focusing window (clicking at {x}, {y})")
    pyautogui.click(x, y)
    time.sleep(0.5)

def get_active_window_title():
    """Get the title of the currently active window."""
    try:
        if IS_MAC:
            import Quartz
            window_list = Quartz.CGWindowListCopyWindowInfo(
                Quartz.kCGWindowListOptionOnScreenOnly | Quartz.kCGWindowListExcludeDesktopElements,
                Quartz.kCGNullWindowID
            )
            for window in window_list:
                if window.get('kCGWindowLayer', 0) == 0:
                    owner = window.get('kCGWindowOwnerName', '')
                    title = window.get('kCGWindowName', '')
                    return f"{owner} - {title}".lower()
        else:
            import pygetwindow as gw
            active = gw.getActiveWindow()
            if active:
                return active.title.lower()
    except Exception as e:
        log(f"Could not get active window: {e}")
    return ""

def is_ide_active():
    """Check if an IDE is currently the active window."""
    window_title = get_active_window_title()
    return any(ide_name in window_title for ide_name in IDE_APPS)

def toggle_pause():
    """Toggle the paused state."""
    global paused
    with paused_lock:
        paused = not paused
        log(f"{'Paused' if paused else 'Resumed'} by hotkey")

def on_press(key):
    """Hotkey listener callback."""
    if key == PAUSE_HOTKEY:
        toggle_pause()

def start_hotkey_listener():
    """Start the global hotkey listener in a separate thread."""
    listener = keyboard.Listener(on_press=on_press)
    listener.daemon = True
    listener.start()
    log(f"Hotkey listener started. Press {PAUSE_HOTKEY} to pause/resume.")

def create_tray_icon():
    """Create a simple icon for the system tray."""
    # Create a 64x64 image with a circle
    image = Image.new('RGB', (64, 64), color='white')
    dc = ImageDraw.Draw(image)
    dc.ellipse([8, 8, 56, 56], fill='green', outline='darkgreen')
    return image

def on_quit(icon, item):
    """Quit the application from system tray."""
    log("Quitting from system tray...")
    icon.stop()
    save_stats()
    sys.exit(0)

def on_pause_resume(icon, item):
    """Toggle pause/resume from system tray."""
    toggle_pause()
    # Update the icon menu (this will refresh on next interaction)

def on_view_stats(icon, item):
    """Display statistics in console."""
    display_stats()

def get_tray_menu():
    """Create the system tray menu."""
    return Menu(
        MenuItem('Pause/Resume', on_pause_resume),
        MenuItem('View Statistics', on_view_stats),
        MenuItem('Quit', on_quit)
    )

def start_system_tray():
    """Start the system tray icon in a separate thread."""
    icon = Icon(
        "Anti-Idle",
        create_tray_icon(),
        "Anti-Idle Script",
        menu=get_tray_menu()
    )

    def run_icon():
        icon.run()

    tray_thread = threading.Thread(target=run_icon, daemon=True)
    tray_thread.start()
    log("System tray icon started.")

def save_stats():
    """Save statistics to file."""
    try:
        stats['total_runtime'] = time.time() - stats['session_start'] if stats['session_start'] else 0
        with open(STATS_FILE, 'w') as f:
            json.dump(stats, f, indent=2)
        log(f"Statistics saved to {STATS_FILE}")
    except Exception as e:
        log(f"Error saving statistics: {e}")

def display_stats():
    """Display current statistics."""
    runtime = time.time() - stats['session_start'] if stats['session_start'] else 0
    runtime_str = time.strftime("%H:%M:%S", time.gmtime(runtime))

    print("\n" + "="*50)
    print("ANTI-IDLE STATISTICS")
    print("="*50)
    print(f"Session Runtime:     {runtime_str}")
    print(f"Mouse Movements:     {stats['mouse_moves']}")
    print(f"Keystrokes:          {stats['keystrokes']}")
    print(f"App Switches:        {stats['app_switches']}")
    print(f"IDE Tab Switches:    {stats['ide_tab_switches']}")
    print(f"Scrolls:             {stats['scrolls']}")
    print(f"Double Clicks:       {stats['double_clicks']}")

    if runtime > 0:
        actions_per_min = (sum([
            stats['mouse_moves'],
            stats['keystrokes'],
            stats['app_switches'],
            stats['ide_tab_switches'],
            stats['scrolls'],
            stats['double_clicks']
        ]) / runtime) * 60
        print(f"Actions per Minute:  {actions_per_min:.2f}")
    print("="*50 + "\n")

def simulate_activity():
    log("Starting Anti-Idle Simulation. Press Ctrl+C in this terminal to stop.")
    log(f"Press {PAUSE_HOTKEY} to pause/resume.")

    # Initialize statistics
    stats['session_start'] = time.time()

    # Start hotkey listener
    start_hotkey_listener()

    # Start system tray
    start_system_tray()

    last_move = time.time()
    last_type = time.time()
    last_tab = time.time()
    last_ide_tab = time.time()
    last_double_click = time.time()

    try:
        while True:
            now = time.time()

            # Skip all activities if paused
            if paused:
                time.sleep(1)
                continue

            # Random Mouse Movement with varied easing
            if now - last_move > random.randint(*MOVE_INTERVAL):
                x, y = get_random_pos()
                duration = random.uniform(0.5, 2.5)
                easing = random.choice([
                    pyautogui.easeInOutQuad,
                    pyautogui.easeOutQuad,
                    pyautogui.linear
                ])
                log(f"Moving mouse to ({x}, {y}) over {duration:.2f}s")
                pyautogui.moveTo(x, y, duration=duration, tween=easing)
                stats['mouse_moves'] += 1
                last_move = now

            # Random Key Press (Enhanced with more variety)
            if now - last_type > random.randint(*TYPING_INTERVAL):
                key = random.choice([
                    'shift', 'ctrl', 'alt',
                    'pageup', 'pagedown',
                    'up', 'down', 'left', 'right'
                ])
                log(f"Pressing '{key}' key")
                pyautogui.press(key)
                stats['keystrokes'] += 1
                last_type = now

            # Random App Switch (Mimic multi-tasking)
            if now - last_tab > random.randint(*TAB_SWITCH_INTERVAL):
                repeat = random.randint(1, 2)
                log(f"Simulating App Switch ({APP_SWITCH_KEY.capitalize()}+Tab) x{repeat}")
                pyautogui.keyDown(APP_SWITCH_KEY)
                for _ in range(repeat):
                    time.sleep(0.3)
                    pyautogui.press('tab')
                time.sleep(0.3)
                pyautogui.keyUp(APP_SWITCH_KEY)
                stats['app_switches'] += 1
                last_tab = now

            # Random IDE Tab Switch (Only if IDE is active)
            if now - last_ide_tab > random.randint(*IDE_TAB_SWITCH_INTERVAL):
                if is_ide_active():
                    repeat = random.randint(1, 2)
                    log(f"Simulating IDE Tab Switch ({IDE_TAB_KEY.capitalize()}+Tab) x{repeat}")
                    safe_click_to_focus()
                    pyautogui.keyDown(IDE_TAB_KEY)
                    for _ in range(repeat):
                        time.sleep(0.1)
                        pyautogui.press('tab')
                    pyautogui.keyUp(IDE_TAB_KEY)

                    # Random Mouse Scroll after tab switch with varied speed
                    time.sleep(random.uniform(0.5, 1.5))
                    scroll_amount = random.randint(3, 10) * random.choice([-1, 1])
                    scroll_speed = random.randint(80, 150)  # Varied scroll speed
                    log(f"Scrolling {'down' if scroll_amount < 0 else 'up'} {abs(scroll_amount)} clicks")
                    pyautogui.scroll(scroll_amount * scroll_speed)
                    stats['scrolls'] += 1
                    stats['ide_tab_switches'] += 1
                else:
                    log("IDE not active, skipping IDE tab switch")

                last_ide_tab = now

            # Occasional Double Click (new randomization)
            if now - last_double_click > random.randint(120, 300):
                x, y = get_random_pos()
                log(f"Double-clicking at ({x}, {y})")
                pyautogui.doubleClick(x, y)
                stats['double_clicks'] += 1
                last_double_click = now

            # Random micro-pause between action bursts
            if random.random() < 0.1:  # 10% chance
                pause_duration = random.uniform(1, 3)
                log(f"Micro-pause for {pause_duration:.1f}s")
                time.sleep(pause_duration)

            # Sleep briefly to avoid maxing CPU
            time.sleep(1)

    except KeyboardInterrupt:
        log("Anti-Idle Simulation stopped by user.")
        display_stats()
        save_stats()
    except Exception as e:
        log(f"An error occurred: {e}")
        save_stats()

def create_pid_file():
    """Create PID file with current process ID."""
    try:
        with open(PID_FILE, 'w') as f:
            f.write(str(os.getpid()))
        log(f"PID file created: {PID_FILE}")
    except Exception as e:
        log(f"Error creating PID file: {e}")

def remove_pid_file():
    """Remove PID file on exit."""
    try:
        if PID_FILE.exists():
            PID_FILE.unlink()
            log("PID file removed")
    except Exception as e:
        log(f"Error removing PID file: {e}")

def check_already_running():
    """Check if another instance is already running."""
    if not PID_FILE.exists():
        return False

    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())

        # Check if process is still running
        if IS_MAC:
            # On macOS/Linux, check if process exists
            try:
                os.kill(pid, 0)  # Doesn't actually kill, just checks
                return True
            except OSError:
                # Process doesn't exist, remove stale PID file
                PID_FILE.unlink()
                return False
        else:
            # On Windows, use tasklist
            import subprocess
            result = subprocess.run(['tasklist', '/FI', f'PID eq {pid}'],
                                  capture_output=True, text=True)
            if str(pid) in result.stdout:
                return True
            else:
                PID_FILE.unlink()
                return False
    except Exception as e:
        log(f"Error checking for running instance: {e}")
        return False

def daemonize():
    """Daemonize the process (Unix/macOS only)."""
    if IS_MAC:
        try:
            # First fork
            pid = os.fork()
            if pid > 0:
                # Parent process exits
                sys.exit(0)
        except OSError as e:
            log(f"Fork failed: {e}")
            sys.exit(1)

        # Decouple from parent environment
        os.chdir('/')
        os.setsid()
        os.umask(0)

        # Second fork
        try:
            pid = os.fork()
            if pid > 0:
                sys.exit(0)
        except OSError as e:
            log(f"Fork failed: {e}")
            sys.exit(1)

        # Redirect standard file descriptors
        sys.stdout.flush()
        sys.stderr.flush()

        # Redirect to /dev/null
        with open(os.devnull, 'r') as devnull:
            os.dup2(devnull.fileno(), sys.stdin.fileno())
        with open(os.devnull, 'a+') as devnull:
            os.dup2(devnull.fileno(), sys.stdout.fileno())
            os.dup2(devnull.fileno(), sys.stderr.fileno())
    else:
        # Windows doesn't support fork, daemon mode handled by pythonw.exe
        log("Daemon mode on Windows should be started with pythonw.exe")

def parse_arguments():
    """Parse command-line arguments."""
    parser = argparse.ArgumentParser(
        description='Anti-Idle Simulation Script - Prevent system idle state',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  python anti_idle.py              # Run in foreground mode
  python anti_idle.py --daemon     # Run in background daemon mode (macOS/Linux)
  pythonw anti_idle.py --daemon    # Run in background daemon mode (Windows)
        '''
    )

    parser.add_argument(
        '--daemon',
        action='store_true',
        help='Run in background daemon mode (detached from terminal)'
    )

    return parser.parse_args()

def main():
    """Main entry point."""
    global daemon_mode

    # Parse arguments
    args = parse_arguments()
    daemon_mode = args.daemon

    # Setup logging
    setup_logging(daemon=daemon_mode)

    # Check if already running
    if check_already_running():
        log("Another instance is already running. Exiting.")
        sys.exit(1)

    # Create PID file
    create_pid_file()

    # Register cleanup function
    atexit.register(remove_pid_file)

    # Daemonize if requested (Unix/macOS only)
    if daemon_mode and IS_MAC:
        log("Daemonizing process...")
        daemonize()
        # Re-setup logging after daemonization
        setup_logging(daemon=True)
        create_pid_file()  # Recreate PID file with new process ID

    # Start the simulation
    simulate_activity()

if __name__ == "__main__":
    main()
