import pyautogui
import random
import time
import sys
import threading
import ctypes
from datetime import datetime
from PIL import Image, ImageDraw
import pystray
from pynput import keyboard, mouse

# --- Configuration (Synced from AntiIdle) ---
PAUSE_DURATION = 60  # Seconds to pause if manual interaction detected
MOVE_INTERVAL = (10, 30)
TYPING_INTERVAL = (45, 120)
TAB_SWITCH_INTERVAL = (60, 180)
BROWSER_SWITCH_INTERVAL = (30, 90)

# Feature Toggles
ENABLE_MOUSE = True
ENABLE_KEYS = True
ENABLE_APP_SWITCH = False
ENABLE_IDE_SWITCH = True
ENABLE_BROWSER_SWITCH = True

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
        self.should_exit = False
        self.is_paused_by_user = False
        self.is_paused_by_auto = False
        self.last_user_pos = pyautogui.position()
        self.last_activity_time = time.time()
        self.icon = None
        self.thread = None

        # System Detection
        self.is_windows = sys.platform == 'win32'
        self.is_mac = sys.platform == 'darwin'

        if self.is_windows:
            self.user32 = ctypes.windll.user32
        else:
            self.user32 = None

        self.update_screen_bounds()

        self.is_bot_moving = False  # Flag to ignore bot-generated mouse events

        # Setup Global Hotkey Listener (F9) to override Pause
        self.keyboard_listener = keyboard.GlobalHotKeys({
            '<f9>': self.toggle_pause
        })
        self.keyboard_listener.start()

        # Setup Global Mouse Listener (for Auto-Pause)
        self.mouse_listener = mouse.Listener(
            on_move=self.on_mouse_move,
            on_click=self.on_mouse_click,
            on_scroll=self.on_mouse_scroll
        )
        self.mouse_listener.start()

    def on_mouse_move(self, x, y):
        if not self.is_bot_moving:
            self.trigger_auto_pause()

    def on_mouse_click(self, x, y, button, pressed):
        if not self.is_bot_moving:
            self.trigger_auto_pause()

    def on_mouse_scroll(self, x, y, dx, dy):
        if not self.is_bot_moving:
            self.trigger_auto_pause()

    def trigger_auto_pause(self):
        """Called by listeners when manual activity is detected."""
        if not self.is_paused_by_auto:
            self.is_paused_by_auto = True
            self.log(f"Auto-Paused for {PAUSE_DURATION}s", "Manual interaction detected")
            if self.icon and not self.is_paused_by_user:
                self.icon.icon = self.create_image("orange")
                self.update_tray_title()

        # Always update timestamp on activity
        self.last_activity_time = time.time()

    def update_screen_bounds(self):
        """Gets the total virtual screen area (multi-monitor support)."""
        try:
            if self.is_windows:
                user32 = ctypes.windll.user32
                self.v_left = user32.GetSystemMetrics(76)
                self.v_top = user32.GetSystemMetrics(77)
                self.v_width = user32.GetSystemMetrics(78)
                self.v_height = user32.GetSystemMetrics(79)
                self.log(f"Multi-monitor Active: {self.v_width}x{self.v_height} area detected")
            else:
                self.v_left, self.v_top = 0, 0
                self.v_width, self.v_height = pyautogui.size()
                self.log(f"Screen bounds set: {self.v_width}x{self.v_height}")
        except Exception as e:
            self.v_left, self.v_top = 0, 0
            self.v_width, self.v_height = pyautogui.size()
            self.log(f"Primary monitor fallback (Detection failed: {e})")

    def create_image(self, color):
        """Generate a simple colored circle icon."""
        width = 64
        height = 64
        image = Image.new('RGB', (width, height), (255, 255, 255))
        dc = ImageDraw.Draw(image)
        dc.ellipse((8, 8, 56, 56), fill=color)
        return image

    def log(self, message, action=None):
        timestamp = datetime.now().strftime("%H:%M:%S")
        prefix = f"[{timestamp}]"
        if action:
            print(f"{prefix} ACTION: {action} - {message}")
        else:
            print(f"{prefix} {message}")

    def toggle_pause(self):
        """Toggle between Running and Paused states. F9 overrides Auto-Pause."""
        if self.is_paused_by_user or self.is_paused_by_auto:
            self.resume_simulation()
        else:
            self.pause_simulation()

    def resume_simulation(self):
        """Enable simulation and update icon to Green."""
        self.is_paused_by_user = False
        self.is_paused_by_auto = False
        self.log("Resuming Anti-Richard Simulation...")
        if self.icon:
            self.icon.icon = self.create_image("green")
            self.update_tray_title()

    def pause_simulation(self):
        """Disable simulation and update icon to Gold."""
        self.is_paused_by_user = True
        self.log("Paused Anti-Richard Simulation.")
        if self.icon:
            self.icon.icon = self.create_image("gold")
            self.update_tray_title()

    def update_tray_title(self):
        if not self.icon:
            return
        if self.is_paused_by_user:
            self.icon.title = "Anti-Richard: Paused (User)"
        elif self.is_paused_by_auto:
            self.icon.title = "Anti-Richard: Auto-Paused"
        else:
            self.icon.title = "Anti-Richard: Active"

    def quit_app(self, icon, item):
        """Cleanup and exit."""
        self.log("Exiting Anti-Richard Application...")
        self.should_exit = True
        self.is_bot_moving = True

        if hasattr(self, 'keyboard_listener') and self.keyboard_listener:
            self.keyboard_listener.stop()

        if hasattr(self, 'mouse_listener') and self.mouse_listener:
            self.mouse_listener.stop()

        icon.stop()

    def get_active_window_title(self):
        try:
            if self.is_windows:
                hwnd = self.user32.GetForegroundWindow()
                length = self.user32.GetWindowTextLengthW(hwnd)
                buf = ctypes.create_unicode_buffer(length + 1)
                self.user32.GetWindowTextW(hwnd, buf, length + 1)
                return buf.value.lower()
            elif self.is_mac:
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

    def is_browser_active(self):
        title = self.get_active_window_title()
        browsers = ["google chrome", "microsoft edge", "firefox", "brave", "safari", "arc", "opera"]
        return any(b in title for b in browsers)

    def is_ide_active(self):
        title = self.get_active_window_title()
        return any(app in title for app in IDE_APPS) if title else False

    # Old check_user_activity removed (replaced by listeners)
    def check_user_activity(self):
        pass

        current_pos = pyautogui.position()
        if current_pos != self.last_user_pos:
            if not self.is_paused_by_auto:
                self.is_paused_by_auto = True
                self.log(f"Auto-Paused for {PAUSE_DURATION}s", "Manual interaction detected")
                if self.icon and not self.is_paused_by_user:
                    self.icon.icon = self.create_image("orange")
                    self.update_tray_title()

            self.last_activity_time = time.time()
            self.last_user_pos = current_pos

        # Resume if enough time has passed
        if self.is_paused_by_auto and (time.time() - self.last_activity_time > PAUSE_DURATION):
            self.is_paused_by_auto = False
            self.log("Resuming simulation", "Idle timeout reached")
            if self.icon and not self.is_paused_by_user:
                self.icon.icon = self.create_image("green")
                self.update_tray_title()

    def do_mouse_move(self):
        cur_x, cur_y = pyautogui.position()
        if random.random() > 0.3:
            dx, dy = random.randint(-50, 50), random.randint(-50, 50)
            target_x = max(self.v_left, min(self.v_left + self.v_width, cur_x + dx))
            target_y = max(self.v_top, min(self.v_top + self.v_height, cur_y + dy))
            action = "Micro-jiggle"
            duration = random.uniform(0.3, 0.8)
        else:
            target_x = random.randint(self.v_left + 100, self.v_left + self.v_width - 100)
            target_y = random.randint(self.v_top + 100, self.v_top + self.v_height - 100)
            action = "Natural move (Multi-monitor)"
            duration = random.uniform(1.2, 2.5)

        self.log(f"To ({target_x}, {target_y})", action)

        self.is_bot_moving = True
        try:
            pyautogui.moveTo(target_x, target_y, duration=duration, tween=pyautogui.easeInOutQuad)
            self.last_user_pos = pyautogui.position() # Update last known pos to avoid self-trigger (backup)
        finally:
            self.is_bot_moving = False

    def do_keypress(self):
        key = random.choice(['shift', 'ctrl', 'alt'])
        self.log(f"Pressing {key}", "Ghost keystroke")

        self.is_bot_moving = True
        try:
            pyautogui.press(key)
        finally:
            self.is_bot_moving = False

    def do_app_switch(self):
        self.log("Alt+Tab", "App switch")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('alt')
            time.sleep(0.3)
            pyautogui.press('tab')
            time.sleep(0.3)
            pyautogui.keyUp('alt')
        finally:
            self.is_bot_moving = False

    def do_ide_switch(self):
        self.log("Ctrl+Tab + Scroll", "IDE Simulation")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('ctrl')
            pyautogui.press('tab')
            pyautogui.keyUp('ctrl')
            time.sleep(1)
            scroll = random.randint(3, 8) * random.choice([-1, 1])
            pyautogui.scroll(scroll * 100)
        finally:
            self.is_bot_moving = False

    def do_browser_switch(self):
        tab_index = random.randint(1, 5)
        self.log(f"Cycling to Tab {tab_index}", "Browser Simulation")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('ctrl')
            pyautogui.press(str(tab_index))
            pyautogui.keyUp('ctrl')
        finally:
            self.is_bot_moving = False

    def simulation_loop(self):
        """Main worker loop for simulation activities."""
        last_move = 0
        last_type = 0
        last_tab = 0
        last_browser = 0

        while not self.should_exit:
            # Check Resume Condition (Timer check only, activity is monitored by listener)
            if self.is_paused_by_auto and (time.time() - self.last_activity_time > PAUSE_DURATION):
                 self.is_paused_by_auto = False
                 self.log("Resuming simulation", "Idle timeout reached")
                 if self.icon and not self.is_paused_by_user:
                     self.icon.icon = self.create_image("green")
                     self.update_tray_title()


            if not self.is_paused_by_user and not self.is_paused_by_auto:
                now = time.time()

                if ENABLE_MOUSE and (now - last_move > random.randint(*MOVE_INTERVAL)):
                    self.do_mouse_move()
                    last_move = now

                if ENABLE_KEYS and (now - last_type > random.randint(*TYPING_INTERVAL)):
                    self.do_keypress()
                    last_type = now

                if (ENABLE_APP_SWITCH or ENABLE_IDE_SWITCH) and (now - last_tab > random.randint(*TAB_SWITCH_INTERVAL)):
                    if ENABLE_IDE_SWITCH and (not ENABLE_APP_SWITCH or random.random() > 0.5):
                        if self.is_ide_active():
                            self.do_ide_switch()
                    elif ENABLE_APP_SWITCH:
                        self.do_app_switch()
                    last_tab = now

                if ENABLE_BROWSER_SWITCH and (now - last_browser > random.randint(*BROWSER_SWITCH_INTERVAL)):
                    if self.is_browser_active():
                        self.do_browser_switch()
                    last_browser = now

            time.sleep(1)

    def run(self):
        self.log("Anti-Richard Application Started.")
        self.log("Press F9 to Toggle Pause/Resume")

        # Start Worker Thread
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
