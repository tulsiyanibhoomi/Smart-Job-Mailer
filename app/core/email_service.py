import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
import os
import time
from app.utils.logger import get_logger

logger = get_logger()

class EmailService:
    """Handles sending emails via SMTP."""
    
    def __init__(self, sender_email, app_password):
        self.sender_email = sender_email
        self.app_password = app_password
        self.smtp_server = "smtp.gmail.com"
        self.smtp_port = 587
        
    def _create_message(self, recipient_email, subject, body, attachments):
        """Creates the MIMEMultipart email message."""
        msg = MIMEMultipart()
        msg['From'] = self.sender_email
        msg['To'] = recipient_email
        msg['Subject'] = subject

        # Attach body
        msg.attach(MIMEText(body, 'plain'))

        # Attach files
        if attachments:
            for filepath in attachments:
                if not filepath or not os.path.exists(filepath):
                    logger.warning(f"Attachment not found: {filepath}")
                    continue
                    
                try:
                    filename = os.path.basename(filepath)
                    with open(filepath, "rb") as attachment:
                        part = MIMEBase('application', 'octet-stream')
                        part.set_payload(attachment.read())
                    
                    encoders.encode_base64(part)
                    part.add_header(
                        'Content-Disposition',
                        f'attachment; filename= {filename}',
                    )
                    msg.attach(part)
                except Exception as e:
                    logger.error(f"Failed to attach file {filepath}: {e}")
                    
        return msg

    def send_email(self, recipient_email, subject, body, attachments=None):
        """
        Sends a single email. 
        Returns (True, "") on success, or (False, "Error message") on failure.
        """
        if not self.sender_email or not self.app_password:
            return False, "Sender credentials not configured."
            
        try:
            msg = self._create_message(recipient_email, subject, body, attachments)
            
            # Connect to SMTP server
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.app_password)
            
            # Send email
            text = msg.as_string()
            server.sendmail(self.sender_email, recipient_email, text)
            server.quit()
            
            logger.info(f"Email sent successfully to {recipient_email}")
            return True, "Email sent successfully."
            
        except smtplib.SMTPAuthenticationError:
            error_msg = "SMTP Authentication Error. Check App Password."
            logger.error(error_msg)
            return False, error_msg
        except smtplib.SMTPRecipientsRefused:
            error_msg = f"Recipient {recipient_email} refused."
            logger.error(error_msg)
            return False, error_msg
        except smtplib.SMTPException as e:
            error_msg = f"SMTP Error: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            logger.error(error_msg)
            return False, error_msg

    def test_connection(self):
        """Tests the SMTP connection using provided credentials."""
        try:
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.sender_email, self.app_password)
            server.quit()
            return True, "Connection successful!"
        except Exception as e:
            logger.error(f"Test connection failed: {e}")
            return False, str(e)
