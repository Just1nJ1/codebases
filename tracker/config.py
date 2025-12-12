import os
from pathlib import Path

# Data storage
BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "data.json"

# Auth
DEFAULT_USERNAME = "admin"
DEFAULT_PASSWORD = "password"  # In production, use hashed passwords

# Notifications (Linux specific for notify-send)
NOTIFY_CMD = "notify-send"
NOTIFY_TIMEOUT = 5000  # ms

# Export formats
EXPORT_DIR = BASE_DIR / "exports"
EXPORT_DIR.mkdir(exist_ok=True)

# App settings
CHECK_REMINDERS_INTERVAL = 3600  # seconds, for periodic checks in GUI/loop

