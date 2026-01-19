# --- Configuration ---
PAUSE_DURATION = 60  # Seconds to pause if manual interaction detected

# Intervals (min, max) in seconds
MOVE_INTERVAL = (3, 10)
TYPING_INTERVAL = (15, 30)
APP_SWITCH_INTERVAL = (25, 45)
IDE_SWITCH_INTERVAL = (15, 30)
BROWSER_SWITCH_INTERVAL = (15, 30)

# Feature Toggles
ENABLE_MOUSE = True
ENABLE_KEYS = True
ENABLE_APP_SWITCH = True
ENABLE_IDE_SWITCH = True
ENABLE_BROWSER_SWITCH = True

# App Awareness
IDE_APPS = [
    'code', 'vscode', 'visual studio code', 'pycharm', 'intellij', 'webstorm',
    'phpstorm', 'sublime', 'atom', 'vim', 'emacs', 'neovim', 'eclipse',
    'netbeans', 'android studio', 'xcode', 'cursor'
]

BROWSER_APPS = [
    'google chrome', 'chrome', 'safari', 'firefox', 'microsoft edge', 'edge',
    'msedge', 'brave', 'arc', 'opera'
]
