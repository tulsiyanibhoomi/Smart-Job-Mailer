import customtkinter as ctk
from tkinter import filedialog, messagebox
import threading
import time
import os
from app.core.email_service import EmailService
from app.core.validator import Validator
from app.ui.components.preview_dialog import PreviewDialog
from app.ui.components.progress_dialog import ProgressDialog
from app.utils.logger import get_logger

logger = get_logger()

class QuickSendTab(ctk.CTkFrame):
    def __init__(self, master, settings_manager, db_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.settings = settings_manager
        self.db = db_manager
        
        self.valid_emails = []
        self.resume_path = self.settings.get("default_resume", "")
        self.cover_letter_path = ""
        
        self._create_widgets()
        self._load_defaults()

    def _create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # --- Left Column: Recipients List ---
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, rowspan=3, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(left_frame, text="Recipients List", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        ctk.CTkLabel(left_frame, text="Paste emails (separated by commas, spaces, or newlines):", text_color="gray").pack(anchor="w")
        
        self.emails_textbox = ctk.CTkTextbox(left_frame, height=200)
        self.emails_textbox.pack(fill="x", pady=5)
        self.emails_textbox.bind("<KeyRelease>", self._validate_emails)
        
        # Stats
        self.stats_label = ctk.CTkLabel(left_frame, text="Valid: 0 | Invalid: 0 | Duplicates removed: 0", text_color="#17a2b8")
        self.stats_label.pack(anchor="w", pady=5)
        
        # Attachments Section
        ctk.CTkLabel(left_frame, text="Attachments", font=("Arial", 18, "bold")).pack(anchor="w", pady=(20, 10))
        
        resume_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        resume_frame.pack(fill="x", pady=5)
        self.resume_label = ctk.CTkLabel(resume_frame, text="Resume: Not Selected", text_color="gray", width=220, anchor="w")
        self.resume_label.pack(side="left")
        ctk.CTkButton(resume_frame, text="Browse", width=70, command=self._browse_resume).pack(side="right")
        
        cover_frame = ctk.CTkFrame(left_frame, fg_color="transparent")
        cover_frame.pack(fill="x", pady=5)
        self.cover_label = ctk.CTkLabel(cover_frame, text="Cover Letter: Not Selected", text_color="gray", width=220, anchor="w")
        self.cover_label.pack(side="left")
        ctk.CTkButton(cover_frame, text="Browse", width=70, command=self._browse_cover).pack(side="right")

        # --- Right Column: Email Content ---
        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.grid(row=0, column=1, rowspan=3, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(right_frame, text="Email Content", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        
        ctk.CTkLabel(right_frame, text="Note: Placeholders are NOT supported in Quick Send.", text_color="#ffc107", font=("Arial", 12)).pack(anchor="w", pady=(0, 5))
        
        self.subject_entry = ctk.CTkEntry(right_frame, placeholder_text="Subject", width=400)
        self.subject_entry.pack(pady=10, anchor="w", fill="x")
        
        self.body_textbox = ctk.CTkTextbox(right_frame, wrap="word")
        self.body_textbox.pack(fill="both", expand=True, pady=5)
        
        # Delay setting
        delay_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        delay_frame.pack(fill="x", pady=5)
        ctk.CTkLabel(delay_frame, text="Delay between emails:").pack(side="left", padx=(0, 10))
        self.delay_var = ctk.StringVar(value=str(self.settings.get("email_delay", 30)))
        self.delay_menu = ctk.CTkOptionMenu(delay_frame, values=["0", "15", "30", "45", "60", "90"], variable=self.delay_var, width=80)
        self.delay_menu.pack(side="left")
        ctk.CTkLabel(delay_frame, text="seconds").pack(side="left", padx=(10, 0))
        
        # --- Bottom Buttons ---
        btn_frame = ctk.CTkFrame(right_frame, fg_color="transparent")
        btn_frame.pack(fill="x", pady=10)
        
        self.send_btn = ctk.CTkButton(btn_frame, text="Preview & Send All", command=self._preview_and_send)
        self.send_btn.pack(side="right")

    def _load_defaults(self):
        if self.resume_path:
            filename = self.resume_path.split("/")[-1]
            self.resume_label.configure(text=f"Resume: {filename}", text_color=("black", "white"))

        default_body = (
            "Dear Hiring Team,\n\n"
            "I am writing to express my interest in any suitable job or internship opportunities at {Company}. "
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

    def _validate_emails(self, event=None):
        raw_text = self.emails_textbox.get("0.0", "end")
        valid, invalid, duplicates = Validator.process_email_list(raw_text)
        self.valid_emails = valid
        
        color = "#28a745" if valid else "#17a2b8"
        if invalid:
            color = "#dc3545"
            
        self.stats_label.configure(
            text=f"Valid: {len(valid)} | Invalid: {len(invalid)} | Duplicates removed: {duplicates}",
            text_color=color
        )

    def _preview_and_send(self):
        self._validate_emails() # Ensure up-to-date
        
        if not self.valid_emails:
            messagebox.showerror("Error", "Please provide at least one valid email address.")
            return
            
        subject = self.subject_entry.get().strip()
        body = self.body_textbox.get("0.0", "end").strip()
        
        if not subject:
            messagebox.showerror("Error", "Subject is required.")
            return
            
        if not self.resume_path:
            messagebox.showerror("Error", "Please select a resume to attach.")
            return
            
        attachments = [self.resume_path]
        if self.cover_letter_path:
            attachments.append(self.cover_letter_path)
            
        # Show preview for the first email
        dialog = PreviewDialog(self, f"{self.valid_emails[0]} (and {len(self.valid_emails)-1} others)", subject, body, attachments)
        if dialog.get_result():
            self._start_sending(subject, body, attachments)

    def _start_sending(self, subject, body, attachments):
        sender_email = self.settings.get("sender_email")
        app_password = self.settings.get("app_password")
        
        if not sender_email or not app_password:
            messagebox.showerror("Error", "Please configure your email settings first.")
            return
            
        delay = int(self.delay_var.get())
        emails_to_send = list(self.valid_emails)
        
        progress_dialog = ProgressDialog(self, len(emails_to_send))
        self.send_btn.configure(state="disabled")
        
        def send_task():
            service = EmailService(sender_email, app_password)
            
            for i, email in enumerate(emails_to_send):
                if progress_dialog.is_cancelled:
                    break
                    
                success, msg = service.send_email(email, subject, body, attachments)
                
                status = "Sent" if success else "Failed"
                self.db.log_email(email, "", "", status, msg if not success else "")
                
                # Use after to safely update UI from thread
                self.after(0, progress_dialog.update_progress, email, success)
                
                # Apply delay if not the last email and not cancelled
                if i < len(emails_to_send) - 1 and not progress_dialog.is_cancelled and delay > 0:
                    for _ in range(delay * 2): # Check for cancel every 0.5s
                        if progress_dialog.is_cancelled:
                            break
                        time.sleep(0.5)
            
            self.after(0, self._on_send_complete, progress_dialog)
            
        threading.Thread(target=send_task, daemon=True).start()

    def _on_send_complete(self, progress_dialog):
        self.send_btn.configure(state="normal")
        if not progress_dialog.is_cancelled:
            messagebox.showinfo("Complete", f"Finished sending to {progress_dialog.total_count} recipients.")
            self.emails_textbox.delete("0.0", "end")
            self._validate_emails()
