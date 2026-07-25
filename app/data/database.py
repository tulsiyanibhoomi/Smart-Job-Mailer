import sqlite3
import os
from datetime import datetime
from app.utils.constants import DB_FILE, LOGS_TABLE
from app.utils.logger import get_logger

logger = get_logger()

class DatabaseManager:
    """Manages SQLite database for email logs."""
    
    def __init__(self, db_path=DB_FILE):
        self.db_path = db_path
        self._initialize_db()

    def _get_connection(self):
        return sqlite3.connect(self.db_path)

    def _initialize_db(self):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f"""
                    CREATE TABLE IF NOT EXISTS {LOGS_TABLE} (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        timestamp TEXT NOT NULL,
                        recipient_email TEXT NOT NULL,
                        company TEXT,
                        role TEXT,
                        status TEXT NOT NULL,
                        error_message TEXT
                    )
                """)
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")

    def log_email(self, recipient_email, company, role, status, error_message=""):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                cursor.execute(f"""
                    INSERT INTO {LOGS_TABLE} 
                    (timestamp, recipient_email, company, role, status, error_message)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (timestamp, recipient_email, company, role, status, error_message))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Failed to log email to DB: {e}")
            return False

    def get_logs(self):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f"SELECT * FROM {LOGS_TABLE} ORDER BY timestamp DESC")
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Failed to fetch logs from DB: {e}")
            return []
            
    def clear_logs(self):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(f"DELETE FROM {LOGS_TABLE}")
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Failed to clear logs: {e}")
            return False
