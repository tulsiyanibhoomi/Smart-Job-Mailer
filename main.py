import sys
import os

# Add the project root to sys.path so modules can be found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.ui.main_window import MainWindow
from app.data.settings_manager import SettingsManager
from app.data.database import DatabaseManager
from app.utils.logger import get_logger

logger = get_logger()

def main():
    logger.info("Starting Smart Job Mailer...")
    
    try:
        # Initialize Data Managers
        settings_manager = SettingsManager()
        db_manager = DatabaseManager()
        
        # Initialize and Run UI
        app = MainWindow(settings_manager, db_manager)
        app.mainloop()
        
    except Exception as e:
        logger.critical(f"Application failed to start: {e}", exc_info=True)

if __name__ == "__main__":
    main()
