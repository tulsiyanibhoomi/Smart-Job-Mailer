import re
from app.utils.logger import get_logger

logger = get_logger()

class Validator:
    """Handles data validation like email addresses."""

    EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$')

    @classmethod
    def is_valid_email(cls, email):
        """Checks if a single email address is valid."""
        if not email or not isinstance(email, str):
            return False
        return bool(cls.EMAIL_REGEX.match(email.strip()))

    @classmethod
    def process_email_list(cls, text):
        """
        Processes a raw text containing emails separated by commas, spaces, or newlines.
        Returns a tuple of (valid_emails, invalid_emails, duplicates_removed).
        """
        # Split by comma, space, or newline
        raw_emails = re.split(r'[,\s\n]+', text)
        
        valid_emails = set()
        invalid_emails = set()
        total_raw = 0
        
        for email in raw_emails:
            email = email.strip()
            if not email:
                continue
            
            total_raw += 1
            if cls.is_valid_email(email):
                valid_emails.add(email)
            else:
                invalid_emails.add(email)
                
        valid_list = list(valid_emails)
        invalid_list = list(invalid_emails)
        
        duplicates_removed = total_raw - (len(valid_list) + len(invalid_list))
        
        return valid_list, invalid_list, max(0, duplicates_removed)
