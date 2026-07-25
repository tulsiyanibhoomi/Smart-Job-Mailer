import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import os
from app.core.email_service import EmailService
from app.core.template_engine import TemplateEngine
from app.core.validator import Validator
from app.ui.components.preview_dialog import PreviewDialog
from app.utils.logger import get_logger

logger = get_logger()

class SingleEmailTab(ctk.CTkFrame):
    def __init__(self, master, settings_manager, db_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.settings = settings_manager
        self.db = db_manager
        self.resume_path = self.settings.get("default_resume", "")
        self.cover_letter_path = ""
        
        self._create_widgets()
        self._load_defaults()

    def _create_widgets(self):
        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Left Column: Inputs ---
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, rowspan=3, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(left_frame, text="Recipient Details", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        
        self.company_entry = ctk.CTkEntry(left_frame, placeholder_text="Company Name (Required)", width=300)
        self.company_entry.pack(pady=5, anchor="w")
        
        self.hr_name_entry = ctk.CTkEntry(left_frame, placeholder_text="HR Name (Optional)", width=300)
        self.hr_name_entry.pack(pady=5, anchor="w")
        
        self.hr_email_entry = ctk.CTkEntry(left_frame, placeholder_text="HR Email (Required)", width=300)
        self.hr_email_entry.pack(pady=5, anchor="w")
        
        self.role_entry = ctk.CTkEntry(left_frame, placeholder_text="Job Role (Optional)", width=300)
        self.role_entry.pack(pady=5, anchor="w")
        
        self.subject_entry = ctk.CTkEntry(left_frame, placeholder_text="Subject", width=300)
        self.subject_entry.pack(pady=20, anchor="w")
        
        # Attachments Section
        ctk.CTkLabel(left_frame, text="Attachments", font=("Arial", 18, "bold")).pack(anchor="w", pady=(10, 10))
        
        # Resume
        resume_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        resume_frame.pack(fill="x", pady=5)
        self.resume_label = ctk.CTkLabel(resume_frame, text="Resume: Not Selected", text_color="gray", width=220, anchor="w")
        self.resume_label.pack(side="left")
        ctk.CTkButton(resume_frame, text="Browse", width=70, command=self._browse_resume).pack(side="right")
        
        # Cover Letter
        cover_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        cover_frame.pack(fill="x", pady=5)
        self.cover_label = ctk.CTkLabel(cover_frame, text="Cover Letter: Not Selected", text_color="gray", width=220, anchor="w")
        self.cover_label.pack(side="left")
        ctk.CTkButton(cover_frame, text="Browse", width=70, command=self._browse_cover).pack(side="right")

        # --- Right Column: Email Body ---
        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.grid(row=0, column=1, rowspan=3, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(right_frame, text="Email Body", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        
        # Placeholders help
        help_text = "Available Placeholders: {Company}, {HR_Name}, {Role}"
        ctk.CTkLabel(right_frame, text=help_text, text_color="gray", font=("Arial", 12)).pack(anchor="w", pady=(0, 5))
        
        self.body_textbox = ctk.CTkTextbox(right_frame, wrap="word")
        self.body_textbox.pack(fill="both", expand=True, pady=5)
        
        # --- Bottom Buttons ---
        btn_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10)
        
        self.preview_btn = ctk.CTkButton(btn_frame, text="Preview & Send", command=self._preview_email)
        self.preview_btn.pack(side="right")

    def _load_defaults(self):
        """Loads default subject and resume."""
        self.subject_entry.insert(0, self.settings.get("default_subject", ""))
        
        if self.resume_path:
            filename = self.resume_path.split("/")[-1]
            self.resume_label.configure(text=f"Resume: {filename}", text_color=("black", "white"))
            
        # Default Body template
        default_body = (
            "Dear {HR_Name},\n\n"
            "I am writing to express my interest in the {Role} position at {Company}. "
            "I am currently pursuing a Bachelor's degree in Computer Science and have developed a strong foundation in programming, SQL, Python, data analysis, and software development through academic projects and continuous learning.\n\n"
            "I would be grateful if you could consider my application for any current or upcoming opportunities that match my profile. Please find my resume attached for your review.\n\n"
            "Thank you for taking the time to review my application. I appreciate your consideration and look forward to hearing from you.\n\n"
            "Kind regards\n"
        )

        name = self.settings.get("signature_name", "").strip()
        phone = self.settings.get("signature_phone", "").strip()
        github = self.settings.get("signature_github", "").strip()
        linkedin = self.settings.get("signature_linkedin", "").strip()
        
        signature_parts = []
        if name: signature_parts.append(name)
        if phone: signature_parts.append(f"Phone: {phone}")
        if github: signature_parts.append(f"GitHub: {github}")
        if linkedin: signature_parts.append(f"LinkedIn: {linkedin}")
        
        if signature_parts:
            default_body += "\n" + "\n".join(signature_parts) + "\n"

        self.body_textbox.insert("0.0", default_body)

    def _browse_resume(self):
        path = filedialog.askopenfilename(initialdir=os.path.expanduser("~"), filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.resume_path = path
            filename = path.split("/")[-1]
            self.resume_label.configure(text=f"Resume: {filename}", text_color=("black", "white"))

    def _browse_cover(self):
        path = filedialog.askopenfilename(initialdir=os.path.expanduser("~"), filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.cover_letter_path = path
            filename = path.split("/")[-1]
            self.cover_label.configure(text=f"Cover Letter: {filename}", text_color=("black", "white"))

    def _get_form_data(self):
        company = self.company_entry.get().strip()
        hr_name = self.hr_name_entry.get().strip()
        hr_email = self.hr_email_entry.get().strip()
        role = self.role_entry.get().strip()
        subject_raw = self.subject_entry.get().strip()
        body_raw = self.body_textbox.get("0.0", "end").strip()
        
        return company, hr_name, hr_email, role, subject_raw, body_raw

    def _validate_inputs(self, company, hr_email):
        if not company:
            messagebox.showerror("Error", "Company Name is required.")
            return False
        if not hr_email:
            messagebox.showerror("Error", "HR Email is required.")
            return False
        if not Validator.is_valid_email(hr_email):
            messagebox.showerror("Error", "Invalid HR Email format.")
            return False
        if not self.resume_path:
            messagebox.showerror("Error", "Please select a resume to attach.")
            return False
        return True

    def _preview_email(self):
        company, hr_name, hr_email, role, subject_raw, body_raw = self._get_form_data()
        
        if not self._validate_inputs(company, hr_email):
            return
            
        # Replace placeholders
        subject = TemplateEngine.render(subject_raw, company, hr_name, role)
        body = TemplateEngine.render(body_raw, company, hr_name, role)
        
        attachments = [self.resume_path]
        if self.cover_letter_path:
            attachments.append(self.cover_letter_path)
            
        # Show Preview Dialog
        dialog = PreviewDialog(self, hr_email, subject, body, attachments)
        if dialog.get_result():
            # User clicked Send
            self._send_email(hr_email, subject, body, attachments, company, role)

    def _send_email(self, recipient, subject, body, attachments, company, role):
        sender_email = self.settings.get("sender_email")
        app_password = self.settings.get("app_password")
        
        if not sender_email or not app_password:
            messagebox.showerror("Error", "Please configure your email settings first in the Settings tab.")
            return
            
        self.preview_btn.configure(state="disabled", text="Sending...")
        
        # Run in thread to not freeze UI
        def send_task():
            service = EmailService(sender_email, app_password)
            success, msg = service.send_email(recipient, subject, body, attachments)
            
            # Log to DB
            status = "Sent" if success else "Failed"
            self.db.log_email(recipient, company, role, status, msg if not success else "")
            
            # Update UI in main thread
            self.after(0, self._on_send_complete, success, msg)
            
        threading.Thread(target=send_task, daemon=True).start()

    def _on_send_complete(self, success, message):
        self.preview_btn.configure(state="normal", text="Preview & Send")
        if success:
            messagebox.showinfo("Success", message)
            # Clear some fields for next entry
            self.company_entry.delete(0, 'end')
            self.hr_email_entry.delete(0, 'end')
            self.hr_name_entry.delete(0, 'end')
        else:
            messagebox.showerror("Failed", message)
