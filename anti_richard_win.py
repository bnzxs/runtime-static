import pyautogui
import random
import time
import threading
import ctypes
from datetime import datetime
from PIL import Image, ImageDraw
import pystray
from pynput import keyboard, mouse

# Local Imports
import anti_richard_config as config

class AntiRichardWin:
    def __init__(self):
        self.should_exit = False
        self.is_paused_by_user = False
        self.is_paused_by_auto = False
        self.last_user_pos = pyautogui.position()
        self.last_activity_time = time.time()
        self.icon = None
        self.thread = None
        self.last_logged_title = ""

        self.user32 = ctypes.windll.user32

        # Windows Screen Bounds
        self.v_left = self.user32.GetSystemMetrics(76)
        self.v_top = self.user32.GetSystemMetrics(77)
        self.v_width = self.user32.GetSystemMetrics(78)
        self.v_height = self.user32.GetSystemMetrics(79)
        self.log(f"Windows Multi-monitor bounds: {self.v_width}x{self.v_height} at ({self.v_left}, {self.v_top})")

        self.is_bot_moving = False

        # Setup Global Listeners
        self.keyboard_listener = keyboard.GlobalHotKeys({'<f9>': self.toggle_pause})
        self.keyboard_listener.start()

        self.mouse_listener = mouse.Listener(
            on_move=self.on_mouse_move, on_click=self.on_mouse_click, on_scroll=self.on_mouse_scroll
        )
        self.mouse_listener.start()

    def on_mouse_move(self, x, y):
        if not self.is_bot_moving: self.trigger_auto_pause()

    def on_mouse_click(self, x, y, button, pressed):
        if not self.is_bot_moving: self.trigger_auto_pause()

    def on_mouse_scroll(self, x, y, dx, dy):
        if not self.is_bot_moving: self.trigger_auto_pause()

    def trigger_auto_pause(self):
        if not self.is_paused_by_auto:
            self.is_paused_by_auto = True
            self.log(f"Auto-Paused for {config.PAUSE_DURATION}s", "Manual interaction detected")
            self.update_tray_state("orange")
        self.last_activity_time = time.time()

    def log(self, message, action=None):
        ts = datetime.now().strftime("%H:%M:%S")
        print(f"[{ts}] ACTION: {action} - {message}" if action else f"[{ts}] {message}")

    def toggle_pause(self):
        if self.is_paused_by_user or self.is_paused_by_auto:
            self.resume_simulation()
        else:
            self.pause_simulation()

    def resume_simulation(self):
        self.is_paused_by_user = self.is_paused_by_auto = False
        self.log("Resuming Simulation...")
        self.update_tray_state("green")

    def pause_simulation(self):
        self.is_paused_by_user = True
        self.log("Paused Simulation.")
        self.update_tray_state("gold")

    def update_tray_state(self, color):
        if self.icon:
            self.icon.icon = self.create_image(color)
            if self.is_paused_by_user: self.icon.title = "Anti-Richard: Paused (User)"
            elif self.is_paused_by_auto: self.icon.title = "Anti-Richard: Auto-Paused"
            else: self.icon.title = "Anti-Richard: Active"

    def create_image(self, color):
        image = Image.new('RGB', (64, 64), (255, 255, 255))
        ImageDraw.Draw(image).ellipse((8, 8, 56, 56), fill=color)
        return image

    def quit_app(self, icon, item):
        self.log("Exiting...")
        self.should_exit = True
        self.is_bot_moving = True
        self.keyboard_listener.stop()
        self.mouse_listener.stop()
        icon.stop()

    def get_active_app_info(self):
        try:
            hwnd = self.user32.GetForegroundWindow()
            length = self.user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(length + 1)
            self.user32.GetWindowTextW(hwnd, buf, length + 1)
            title = buf.value.lower()
            if title != self.last_logged_title:
                self.last_logged_title = title
                self.log(f"Active App Changed: '{title}'")
            return None, title
        except Exception: pass
        return None, ""

    def is_browser_active(self):
        _, title = self.get_active_app_info()
        return any(b in title for b in config.BROWSER_APPS)

    def is_ide_active(self):
        _, title = self.get_active_app_info()
        return any(ide in title for ide in config.IDE_APPS) if title else False

    def do_mouse_move(self):
        cur_x, cur_y = pyautogui.position()
        if random.random() > 0.3:
            dx, dy = random.randint(-50, 50), random.randint(-50, 50)
            tx = max(self.v_left, min(self.v_left + self.v_width, cur_x + dx))
            ty = max(self.v_top, min(self.v_top + self.v_height, cur_y + dy))
            act, dur = "Micro-jiggle", random.uniform(0.3, 0.8)
        else:
            tx = random.randint(self.v_left + 100, self.v_left + self.v_width - 100)
            ty = random.randint(self.v_top + 100, self.v_top + self.v_height - 100)
            act, dur = "Natural move", random.uniform(1.2, 2.5)

        self.log(f"To ({tx}, {ty})", act)
        self.is_bot_moving = True
        try:
            pyautogui.moveTo(tx, ty, duration=dur, tween=pyautogui.easeInOutQuad)
            self.last_user_pos = pyautogui.position()
        finally: self.is_bot_moving = False

    def do_keypress(self):
        key = random.choice(['shift', 'ctrl', 'alt'])
        self.log(f"Pressing {key}", "Ghost keystroke")
        self.is_bot_moving = True
        try: pyautogui.press(key)
        finally: self.is_bot_moving = False

    def do_app_switch(self):
        self.log("Alt+Tab", "App switch")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('alt')
            time.sleep(0.3)
            for _ in range(random.randint(1, 4)):
                pyautogui.press('tab')
                time.sleep(random.uniform(0.1, 0.3))
            time.sleep(0.3)
            pyautogui.keyUp('alt')
        finally: self.is_bot_moving = False

    def do_ide_switch(self):
        presses = random.randint(1, 4)
        self.log(f"Ctrl+Tab ({presses}x) + Jump + Scroll", "IDE Simulation")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('ctrl')
            for _ in range(presses):
                pyautogui.press('tab')
                time.sleep(random.uniform(0.1, 0.3))
            pyautogui.keyUp('ctrl')
            time.sleep(0.5)
            pyautogui.keyDown('ctrl'); pyautogui.press('end'); pyautogui.keyUp('ctrl')
            time.sleep(0.5)
            pyautogui.scroll(random.randint(500, 1500))
        finally: self.is_bot_moving = False

    def do_browser_switch(self):
        presses = random.randint(1, 4)
        self.log(f"Ctrl+Tab ({presses}x) + Scroll", "Browser Simulation")
        self.is_bot_moving = True
        try:
            pyautogui.keyDown('ctrl')
            for _ in range(presses):
                pyautogui.press('tab')
                time.sleep(random.uniform(0.1, 0.3))
            pyautogui.keyUp('ctrl')
            time.sleep(0.5)
            # Upward scroll on Win is positive
            pyautogui.scroll(random.randint(3, 10) * random.choice([-1, 1]) * 100)
        finally: self.is_bot_moving = False

    def simulation_loop(self):
        l_move = l_type = l_app = l_ide = l_browser = 0
        cooldown = 8
        while not self.should_exit:
            if self.is_paused_by_auto and (time.time() - self.last_activity_time > config.PAUSE_DURATION):
                 self.is_paused_by_auto = False
                 self.log("Resuming (Idle timeout reached)")
                 self.update_tray_state("green")

            if not self.is_paused_by_user and not self.is_paused_by_auto:
                now = time.time()
                if config.ENABLE_APP_SWITCH and (now - l_app > random.randint(*config.APP_SWITCH_INTERVAL)):
                    self.do_app_switch()
                    l_app = now
                    l_move, l_ide, l_browser = now + 4, now + cooldown, now + cooldown
                    continue

                if config.ENABLE_MOUSE and (now - l_move > 0) and (now - l_move > random.randint(*config.MOVE_INTERVAL)):
                    self.do_mouse_move(); l_move = now
                if config.ENABLE_KEYS and (now - l_type > random.randint(*config.TYPING_INTERVAL)):
                    self.do_keypress(); l_type = now
                if config.ENABLE_IDE_SWITCH and (now - l_ide > 0) and (now - l_ide > random.randint(*config.IDE_SWITCH_INTERVAL)) and self.is_ide_active():
                    self.do_ide_switch(); l_ide = now
                if config.ENABLE_BROWSER_SWITCH and (now - l_browser > 0) and (now - l_browser > random.randint(*config.BROWSER_SWITCH_INTERVAL)) and self.is_browser_active():
                    self.do_browser_switch(); l_browser = now
            time.sleep(1)

    def run(self):
        threading.Thread(target=self.simulation_loop, daemon=True).start()
        menu = pystray.Menu(pystray.MenuItem("Toggle Pause (F9)", self.toggle_pause), pystray.MenuItem("Quit", self.quit_app))
        self.icon = pystray.Icon("AntiRichardWin", self.create_image("green"), "Anti-Richard (Win): Active", menu)
        self.icon.run()

if __name__ == "__main__":
    AntiRichardWin().run()
