import pyautogui
import random
import time
import sys
from datetime import datetime

# System Configuration
IS_MAC = sys.platform == 'darwin'
APP_SWITCH_KEY = 'command' if IS_MAC else 'alt'
IDE_TAB_KEY = 'ctrl'  # Remains same for most IDEs on both platforms

# Interval Configuration
MOVE_INTERVAL = (5, 15)  # Seconds between mouse movements
TYPING_INTERVAL = (30, 90)  # Seconds between keystrokes
TAB_SWITCH_INTERVAL = (30, 120)  # Seconds between App Switch
IDE_TAB_SWITCH_INTERVAL = (30, 120)  # Seconds between internal IDE tab switches

# Disable pyautogui fail-safe (optional, but good to know)
# pyautogui.FAILSAFE = True  # Default is True, moves cursor to top-left to abort

def log(message):
    timestamp = datetime.now().strftime("%H:%M:%S")
    print(f"[{timestamp}] {message}")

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

def simulate_activity():
    log("Starting Anti-Idle Simulation. Press Ctrl+C in this terminal to stop.")

    last_move = time.time()
    last_type = time.time()
    last_tab = time.time()
    last_ide_tab = time.time()

    try:
        while True:
            now = time.time()

            # Random Mouse Movement
            if now - last_move > random.randint(*MOVE_INTERVAL):
                x, y = get_random_pos()
                duration = random.uniform(0.5, 2.0)
                log(f"Moving mouse to ({x}, {y}) over {duration:.2f}s")
                pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
                last_move = now

            # Random Key Press (Non-destructive)
            if now - last_type > random.randint(*TYPING_INTERVAL):
                key = random.choice(['shift', 'ctrl', 'alt'])
                log(f"Pressing '{key}' key")
                pyautogui.press(key)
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
                last_tab = now

            # Random IDE Tab Switch (Mimic switching between files)
            if now - last_ide_tab > random.randint(*IDE_TAB_SWITCH_INTERVAL):
                repeat = random.randint(1, 2)
                log(f"Simulating IDE Tab Switch ({IDE_TAB_KEY.capitalize()}+Tab) x{repeat}")
                safe_click_to_focus()
                pyautogui.keyDown(IDE_TAB_KEY)
                for _ in range(repeat):
                    time.sleep(0.1)
                    pyautogui.press('tab')
                pyautogui.keyUp(IDE_TAB_KEY)

                # Random Mouse Scroll after tab switch to simulate reading
                time.sleep(random.uniform(0.5, 1.5))
                scroll_amount = random.randint(3, 10) * random.choice([-1, 1])
                log(f"Scrolling {'down' if scroll_amount < 0 else 'up'} {abs(scroll_amount)} clicks")
                pyautogui.scroll(scroll_amount * 100)  # 100 is typically one 'click'

                last_ide_tab = now

            # Sleep briefly to avoid maxing CPU
            time.sleep(1)

    except KeyboardInterrupt:
        log("Anti-Idle Simulation stopped by user.")
    except Exception as e:
        log(f"An error occurred: {e}")

if __name__ == "__main__":
    simulate_activity()
