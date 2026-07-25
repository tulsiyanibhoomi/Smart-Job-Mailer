import os

# Application Settings
APP_NAME = "Smart Job Mailer"
APP_VERSION = "1.0.0"
AUTHOR = "Your Name"

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
DB_FILE = os.path.join(BASE_DIR, "mailer_logs.db")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# UI Settings
WINDOW_TITLE = APP_NAME
WINDOW_SIZE = "1100x700"
WINDOW_MIN_SIZE = (900, 600)

# Colors & Themes
THEME_COLOR = "blue"  # CustomTkinter theme: "blue", "dark-blue", "green"
APPEARANCE_MODE = "System"  # "System", "Dark", "Light"

# Colors for specific elements
COLOR_SUCCESS = "#28a745"
COLOR_DANGER = "#dc3545"
COLOR_WARNING = "#ffc107"
COLOR_INFO = "#17a2b8"

# Email Delays (in seconds)
DELAY_OPTIONS = [30, 45, 60, 90]
DEFAULT_DELAY = 30

# Placeholders
PLACEHOLDERS = [
    "{Company}",
    "{HR_Name}",
    "{Role}"
]

# Database Constants
LOGS_TABLE = "email_logs"
