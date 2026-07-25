import pandas as pd
from app.utils.logger import get_logger

logger = get_logger()

class ExcelHandler:
    """Handles reading of Excel and CSV files for Bulk Send."""
    
    @staticmethod
    def read_file(filepath):
        """
        Reads an Excel or CSV file and returns a list of dictionaries.
        Expected columns: Company, HR_Name, HR_Email, Role
        """
        try:
            if filepath.endswith('.csv'):
                df = pd.read_csv(filepath)
            elif filepath.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(filepath)
            else:
                raise ValueError("Unsupported file format. Please use .csv, .xls, or .xlsx")
            
            # Clean column names (strip whitespace)
            df.columns = df.columns.str.strip()
            
            # Ensure required columns exist
            required_cols = ['Company', 'HR_Email']
            missing_cols = [col for col in required_cols if col not in df.columns]
            if missing_cols:
                raise ValueError(f"Missing required columns: {', '.join(missing_cols)}")
            
            # Fill NaN with empty string
            df = df.fillna('')
            
            # Convert to list of dictionaries
            records = df.to_dict('records')
            
            # Validate emails and remove empty ones
            valid_records = []
            for record in records:
                if str(record.get('HR_Email', '')).strip():
                    valid_records.append(record)
                    
            logger.info(f"Successfully read {len(valid_records)} records from {filepath}")
            return valid_records, None
            
        except Exception as e:
            error_msg = f"Failed to read file: {str(e)}"
            logger.error(error_msg)
            return None, error_msg

    @staticmethod
    def export_logs(logs, output_path):
        """Exports logs to an Excel file."""
        try:
            if not logs:
                return False, "No logs to export."
            
            # logs is a list of tuples: (id, timestamp, email, company, role, status, error)
            columns = ['ID', 'Timestamp', 'Recipient Email', 'Company', 'Role', 'Status', 'Error Message']
            df = pd.DataFrame(logs, columns=columns)
            
            # Remove ID column
            df = df.drop(columns=['ID'])
            
            if not output_path.endswith('.xlsx'):
                output_path += '.xlsx'
                
            df.to_excel(output_path, index=False)
            logger.info(f"Successfully exported logs to {output_path}")
            return True, "Export successful!"
            
        except Exception as e:
            error_msg = f"Failed to export logs: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
