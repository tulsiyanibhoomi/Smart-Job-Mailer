import json
import os
from app.utils.constants import SETTINGS_FILE, DEFAULT_DELAY
from app.utils.logger import get_logger

logger = get_logger()

class SettingsManager:
    """Manages application settings loading and saving."""
    
    def __init__(self, filepath=SETTINGS_FILE):
        self.filepath = filepath
        self.settings = self._load_settings()

    def _get_default_settings(self):
        return {
            "sender_email": "",
            "app_password": "",
            "default_resume": "",
            "default_subject": "Application for {Role} - {Company}",
            "email_delay": DEFAULT_DELAY,
            "theme": "System"
        }

    def _load_settings(self):
        if not os.path.exists(self.filepath):
            logger.info("Settings file not found. Creating default settings.")
            self.save_settings(self._get_default_settings())
            return self._get_default_settings()
        
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Merge with defaults to ensure all keys exist
            defaults = self._get_default_settings()
            for key, value in defaults.items():
                if key not in data:
                    data[key] = value
            return data
            
        except Exception as e:
            logger.error(f"Failed to load settings: {e}")
            return self._get_default_settings()

    def save_settings(self, new_settings=None):
        if new_settings is not None:
            self.settings = new_settings
            
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4)
            logger.info("Settings saved successfully.")
            return True
        except Exception as e:
            logger.error(f"Failed to save settings: {e}")
            return False

    def get(self, key, default=None):
        return self.settings.get(key, default)

    def set(self, key, value):
        self.settings[key] = value
        self.save_settings()
