import customtkinter as ctk
from tkinter import filedialog, messagebox, ttk
import threading
import time
import os
from app.core.email_service import EmailService
from app.core.template_engine import TemplateEngine
from app.data.excel_handler import ExcelHandler
from app.ui.components.preview_dialog import PreviewDialog
from app.ui.components.progress_dialog import ProgressDialog
from app.utils.logger import get_logger

logger = get_logger()

class BulkSendTab(ctk.CTkFrame):
    def __init__(self, master, settings_manager, db_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.settings = settings_manager
        self.db = db_manager
        
        self.records = []
        self.resume_path = self.settings.get("default_resume", "")
        self.cover_letter_path = ""
        
        self._create_widgets()
        self._load_defaults()

    def _create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Left Column: Data Source ---
        left_frame = ctk.CTkFrame(self, fg_color="transparent")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(left_frame, text="Data Source (Excel/CSV)", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        
        import_btn = ctk.CTkButton(left_frame, text="Import File", command=self._import_file)
        import_btn.pack(anchor="w", pady=5)
        
        ctk.CTkLabel(left_frame, text="Expected Columns: Company, HR_Name, HR_Email, Role", text_color="gray", font=("Arial", 12)).pack(anchor="w", pady=(0, 10))
        
        self.stats_label = ctk.CTkLabel(left_frame, text="Records loaded: 0", text_color="#17a2b8")
        self.stats_label.pack(anchor="w", pady=5)
        
        # Treeview to show imported data
        tree_frame = ctk.CTkFrame(left_frame)
        tree_frame.pack(fill="both", expand=True, pady=10)
        
        self.tree = ttk.Treeview(tree_frame, columns=("Company", "HR_Email"), show="headings", height=8)
        self.tree.heading("Company", text="Company")
        self.tree.heading("HR_Email", text="Email")
        self.tree.column("Company", width=150)
        self.tree.column("HR_Email", width=200)
        
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)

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

        # --- Right Column: Email Template ---
        right_frame = ctk.CTkFrame(self, fg_color="transparent")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(right_frame, text="Email Template", font=("Arial", 18, "bold")).pack(anchor="w", pady=(0, 10))
        
        help_text = "Use Placeholders: {Company}, {HR_Name}, {Role}"
        ctk.CTkLabel(right_frame, text=help_text, text_color="#28a745", font=("Arial", 12)).pack(anchor="w", pady=(0, 5))
        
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
        
        self.send_btn = ctk.CTkButton(btn_frame, text="Preview First & Send All", command=self._preview_and_send)
        self.send_btn.pack(side="right")

    def _load_defaults(self):
        self.subject_entry.insert(0, self.settings.get("default_subject", ""))
        
        if self.resume_path:
            filename = self.resume_path.split("/")[-1]
            self.resume_label.configure(text=f"Resume: {filename}", text_color=("black", "white"))
            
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

    def _import_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel Files", "*.xlsx *.xls"), ("CSV Files", "*.csv")])
        if not filepath:
            return
            
        records, error = ExcelHandler.read_file(filepath)
        
        if error:
            messagebox.showerror("Error", error)
            return
            
        self.records = records
        self.stats_label.configure(text=f"Records loaded: {len(self.records)}")
        
        # Update Treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        for r in self.records:
            self.tree.insert("", "end", values=(r.get("Company", ""), r.get("HR_Email", "")))
            
        messagebox.showinfo("Success", f"Successfully loaded {len(self.records)} valid records.")

    def _preview_and_send(self):
        if not self.records:
            messagebox.showerror("Error", "Please import an Excel or CSV file first.")
            return
            
        subject_raw = self.subject_entry.get().strip()
        body_raw = self.body_textbox.get("0.0", "end").strip()
        
        if not subject_raw:
            messagebox.showerror("Error", "Subject is required.")
            return
            
        if not self.resume_path:
            messagebox.showerror("Error", "Please select a resume to attach.")
            return
            
        attachments = [self.resume_path]
        if self.cover_letter_path:
            attachments.append(self.cover_letter_path)
            
        # Preview with first record
        first_record = self.records[0]
        company = str(first_record.get("Company", ""))
        hr_name = str(first_record.get("HR_Name", ""))
        hr_email = str(first_record.get("HR_Email", ""))
        role = str(first_record.get("Role", ""))
        
        subject = TemplateEngine.render(subject_raw, company, hr_name, role)
        body = TemplateEngine.render(body_raw, company, hr_name, role)
        
        dialog = PreviewDialog(self, f"{hr_email} (Previewing 1 of {len(self.records)})", subject, body, attachments)
        if dialog.get_result():
            self._start_sending(subject_raw, body_raw, attachments)

    def _start_sending(self, subject_raw, body_raw, attachments):
        sender_email = self.settings.get("sender_email")
        app_password = self.settings.get("app_password")
        
        if not sender_email or not app_password:
            messagebox.showerror("Error", "Please configure your email settings first.")
            return
            
        delay = int(self.delay_var.get())
        
        progress_dialog = ProgressDialog(self, len(self.records))
        self.send_btn.configure(state="disabled")
        
        def send_task():
            service = EmailService(sender_email, app_password)
            
            for i, record in enumerate(self.records):
                if progress_dialog.is_cancelled:
                    break
                    
                company = str(record.get("Company", ""))
                hr_name = str(record.get("HR_Name", ""))
                hr_email = str(record.get("HR_Email", ""))
                role = str(record.get("Role", ""))
                
                # Render templates for each specific record
                subject = TemplateEngine.render(subject_raw, company, hr_name, role)
                body = TemplateEngine.render(body_raw, company, hr_name, role)
                
                success, msg = service.send_email(hr_email, subject, body, attachments)
                
                status = "Sent" if success else "Failed"
                self.db.log_email(hr_email, company, role, status, msg if not success else "")
                
                self.after(0, progress_dialog.update_progress, hr_email, success)
                
                # Apply delay if not the last email and not cancelled
                if i < len(self.records) - 1 and not progress_dialog.is_cancelled and delay > 0:
                    for _ in range(delay * 2):
                        if progress_dialog.is_cancelled:
                            break
                        time.sleep(0.5)
            
            self.after(0, self._on_send_complete, progress_dialog)
            
        threading.Thread(target=send_task, daemon=True).start()

    def _on_send_complete(self, progress_dialog):
        self.send_btn.configure(state="normal")
        if not progress_dialog.is_cancelled:
            messagebox.showinfo("Complete", f"Finished sending to {progress_dialog.total_count} recipients.")
