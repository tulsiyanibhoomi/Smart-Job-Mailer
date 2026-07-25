# Smart Job Mailer

Smart Job Mailer is an automated email application designed to streamline the process of sending job applications or bulk emails. It provides a user-friendly graphical interface built with CustomTkinter, allowing users to send single emails, bulk emails (via Excel), and quickly send templates.

## Features

- **Single Email Sending**: Send customized emails to individual recipients with attachments.
- **Bulk Email Sending**: Import recipients from an Excel file, parse the data, and send personalized emails in bulk.
- **Quick Send**: Quickly send predefined email templates.
- **Customizable Templates**: Define subject lines and email bodies using placeholders for dynamic content.
- **Settings Management**: Configure your Gmail account, app passwords, default resumes, and signature details.
- **Modern UI**: An intuitive dark/light mode interface powered by CustomTkinter.

## Prerequisites

- Python 3.8+
- A Google Account with **2-Step Verification** enabled and an **App Password** created.

## Installation

1. **Clone or Download the Repository**
2. **Navigate to the Project Directory**
   ```bash
   cd smart_job_mailer
   ```
3. **Create a Virtual Environment**
   ```bash
   python -m venv venv
   ```
4. **Activate the Virtual Environment**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```
5. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. **Run the Application**
   ```bash
   python main.py
   ```
2. **Configure Settings**
   - Go to the **Settings** tab.
   - Enter your Gmail address and the **App Password**. (Hover over the info icon `ⓘ` next to the App Password field for instructions on how to create one).
   - Set up your default resume, delay settings, and email signature.
   - Click **Save All Settings**.
3. **Send Emails**
   - Use the **Single Email** tab for one-off emails.
   - Use the **Bulk Send** tab to import contacts from an Excel spreadsheet and send multiple emails automatically.
   - The app will automatically handle attachments and replace placeholders (like `{{name}}`) in the email body.

## Important Note on Google App Passwords

Google no longer supports signing in with just your regular password for third-party apps. You must generate an App Password:
1. Go to your Google Account -> Security.
2. Turn on **2-Step Verification**.
3. Search for **App passwords**.
4. Create a new App password for "Mail" and copy the 16-character code into the application.

## License

This project is open-source and available for personal or educational use.
