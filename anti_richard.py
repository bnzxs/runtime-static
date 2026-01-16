import pyautogui
import random
import time
import sys
import threading
from datetime import datetime
from PIL import Image, ImageDraw
import pystray
from pynput import keyboard

# System Configuration
IS_MAC = sys.platform == 'darwin'
APP_SWITCH_KEY = 'command' if IS_MAC else 'alt'
IDE_TAB_KEY = 'ctrl'

# Interval Configuration
MOVE_INTERVAL = (5, 15)
MOVE_DURATION_RANGE = (0.5, 3.0)
TYPING_INTERVAL = (30, 90)
TAB_SWITCH_INTERVAL = (30, 120)
IDE_TAB_SWITCH_INTERVAL = (30, 120)

# App Awareness
IDE_APPS = [
    'code', 'vscode', 'visual studio code', 'pycharm', 'intellij', 'webstorm',
    'phpstorm', 'sublime', 'atom', 'vim', 'emacs', 'neovim', 'eclipse',
    'netbeans', 'android studio', 'xcode', 'cursor', 'antigravity',
    'chrome', 'google chrome', 'safari', 'firefox', 'edge', 'msedge',
    'brave', 'arc', 'opera'
]

class AntiRichardApp:
    def __init__(self):
        self.running = False
        self.should_exit = False
        self.icon = None
        self.thread = None

        # Setup Global Hotkey Listener (F9)
        self.listener = keyboard.GlobalHotKeys({
            '<f9>': self.toggle_pause
        })
        self.listener.start()

    def create_image(self, color):
        """Generate a simple colored circle icon."""
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), (255, 255, 255))
        dc = ImageDraw.Draw(image)
        dc.ellipse((8, 8, 56, 56), fill=color)
        return image

    def log(self, message):
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] {message}")

    def toggle_pause(self):
        """Toggle between Running and Paused states."""
        if self.running:
            self.stop_simulation()
        else:
            self.start_simulation()

    def start_simulation(self):
        """Enable simulation and update icon to Green."""
        if not self.running:
            self.running = True
            self.log("Resuming Anti-Richard Simulation...")
            if self.icon:
                self.icon.icon = self.create_image("green")

    def stop_simulation(self):
        """Disable simulation and update icon to Yellow."""
        if self.running:
            self.running = False
            self.log("Paused Anti-Richard Simulation.")
            if self.icon:
                self.icon.icon = self.create_image("gold")

    def quit_app(self, icon, item):
        """Cleanup and exit."""
        self.should_exit = True
        self.running = False
        self.listener.stop()
        icon.stop()
        sys.exit(0)

    def get_active_window_title(self):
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
        except Exception:
            pass
        return ""

    def is_ide_active(self):
        title = self.get_active_window_title()
        return any(app in title for app in IDE_APPS) if title else False

    def simulation_loop(self):
        """Main worker loop for simulation activities."""
        last_move = time.time()
        last_type = time.time()
        last_tab = time.time()
        last_ide_tab = time.time()

        while not self.should_exit:
            if self.running:
                now = time.time()

                # Mouse Movement
                if now - last_move > random.randint(*MOVE_INTERVAL):
                    width, height = pyautogui.size()
                    x = random.randint(100, width - 100)
                    y = random.randint(100, height - 100)
                    duration = random.uniform(*MOVE_DURATION_RANGE)

                    self.log(f"Moving to ({x}, {y}) over {duration:.2f}s")
                    pyautogui.moveTo(x, y, duration=duration, tween=pyautogui.easeInOutQuad)
                    last_move = now

                # Key Press
                if now - last_type > random.randint(*TYPING_INTERVAL):
                    key = random.choice(['shift', 'ctrl', 'alt'])
                    self.log(f"Pressing '{key}'")
                    pyautogui.press(key)
                    last_type = now

                # App Switch
                if now - last_tab > random.randint(*TAB_SWITCH_INTERVAL):
                    self.log("Alt+Tab Switch")
                    pyautogui.keyDown(APP_SWITCH_KEY)
                    time.sleep(0.3)
                    pyautogui.press('tab')
                    time.sleep(0.3)
                    pyautogui.keyUp(APP_SWITCH_KEY)
                    last_tab = now

                # IDE Tab Switch
                if now - last_ide_tab > random.randint(*IDE_TAB_SWITCH_INTERVAL):
                    if self.is_ide_active():
                        self.log("IDE Tab Switch + Scroll")
                        pyautogui.keyDown(IDE_TAB_KEY)
                        pyautogui.press('tab')
                        pyautogui.keyUp(IDE_TAB_KEY)

                        time.sleep(1)
                        scroll = random.randint(2, 5) * random.choice([-1, 1])
                        pyautogui.scroll(scroll * 100)
                    last_ide_tab = now

            time.sleep(1)

    def run(self):
        self.log("Anti-Richard Application Started.")
        self.log("Press F9 to Toggle Pause/Resume")

        # Start Worker Thread
        self.running = True
        self.thread = threading.Thread(target=self.simulation_loop, daemon=True)
        self.thread.start()

        # Create System Tray Icon
        menu = pystray.Menu(
            pystray.MenuItem("Toggle Pause/Resume (F9)", self.toggle_pause),
            pystray.MenuItem("Quit", self.quit_app)
        )

        self.icon = pystray.Icon("AntiRichard", self.create_image("green"), "Anti-Richard: Active", menu)
        self.icon.run()

if __name__ == "__main__":
    app = AntiRichardApp()
    app.run()
