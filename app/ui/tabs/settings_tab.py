import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
import threading
import os
from app.core.email_service import EmailService
from app.utils.logger import get_logger

logger = get_logger()

class ToolTip(object):
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.id = None
        self.widget.bind('<Enter>', self.enter)
        self.widget.bind('<Leave>', self.leave)

    def enter(self, event=None):
        self.schedule()

    def leave(self, event=None):
        self.unschedule()
        self.hidetip()

    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(500, self.showtip)

    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)

    def showtip(self, event=None):
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        label = tk.Label(tw, text=self.text, justify='left',
                         background="#2b2b2b", foreground="#ffffff", relief='solid', borderwidth=1,
                         font=("Arial", "10", "normal"), padx=10, pady=5)
        label.pack()

    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()


class SettingsTab(ctk.CTkFrame):
    def __init__(self, master, settings_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.settings = settings_manager
        
        self._create_widgets()
        self._load_settings()

    def _create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Email Account Settings ---
        account_frame = ctk.CTkFrame(self)
        account_frame.grid(row=0, column=0, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(account_frame, text="Gmail Account Settings", font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        ctk.CTkLabel(account_frame, text="Gmail Address:").pack(anchor="w", padx=20)
        self.email_entry = ctk.CTkEntry(account_frame, width=300)
        self.email_entry.pack(anchor="w", padx=20, pady=5)
        
        pwd_label_frame = ctk.CTkFrame(account_frame, fg_color="transparent")
        pwd_label_frame.pack(anchor="w", padx=20)
        
        ctk.CTkLabel(pwd_label_frame, text="App Password:").pack(side="left")
        info_label = ctk.CTkLabel(pwd_label_frame, text=" ⓘ", text_color="gray", cursor="hand2")
        info_label.pack(side="left", padx=(5, 0))
        
        app_pw_tooltip_text = (
            "How to create an App Password:\n\n"
            "1. Go to your Google Account -> Security\n"
            "2. Turn on '2-Step Verification'\n"
            "3. Search for 'App passwords' in your Google Account\n"
            "4. Create a new App password for 'Mail'\n"
            "5. Copy the 16-character password and paste it here."
        )
        ToolTip(info_label, app_pw_tooltip_text)
        
        self.password_entry = ctk.CTkEntry(account_frame, show="*", width=300)
        self.password_entry.pack(anchor="w", padx=20, pady=5)
        
        help_text = "Note: You must use a Gmail 'App Password'.\nRegular passwords will not work if 2FA is enabled."
        ctk.CTkLabel(account_frame, text=help_text, text_color="gray", justify="left").pack(anchor="w", padx=20, pady=10)
        
        self.test_btn = ctk.CTkButton(account_frame, text="Test Connection", command=self._test_connection)
        self.test_btn.pack(anchor="w", padx=20, pady=10)

        # --- Default Settings ---
        default_frame = ctk.CTkFrame(self)
        default_frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(default_frame, text="Default Settings", font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=(20, 10))
        
        # Default Resume
        ctk.CTkLabel(default_frame, text="Default Resume:").pack(anchor="w", padx=20)
        resume_inner = ctk.CTkFrame(default_frame, fg_color="transparent")
        resume_inner.pack(fill="x", padx=20, pady=5)
        self.resume_path_var = ctk.StringVar()
        self.resume_entry = ctk.CTkEntry(resume_inner, textvariable=self.resume_path_var, state="disabled", width=250)
        self.resume_entry.pack(side="left")
        ctk.CTkButton(resume_inner, text="Browse", width=70, command=self._browse_resume).pack(side="right")
        
        # Default Subject
        ctk.CTkLabel(default_frame, text="Default Subject:").pack(anchor="w", padx=20, pady=(10, 0))
        self.subject_entry = ctk.CTkEntry(default_frame, width=300)
        self.subject_entry.pack(anchor="w", padx=20, pady=5)
        
        # Default Delay
        ctk.CTkLabel(default_frame, text="Default Delay (seconds):").pack(anchor="w", padx=20, pady=(10, 0))
        self.delay_var = ctk.StringVar()
        self.delay_menu = ctk.CTkOptionMenu(default_frame, values=["0", "15", "30", "45", "60", "90"], variable=self.delay_var, width=100)
        self.delay_menu.pack(anchor="w", padx=20, pady=5)
        
        # Theme
        ctk.CTkLabel(default_frame, text="Theme:").pack(anchor="w", padx=20, pady=(10, 0))
        self.theme_var = ctk.StringVar()
        self.theme_menu = ctk.CTkOptionMenu(default_frame, values=["System", "Light", "Dark"], variable=self.theme_var, width=100, command=self._change_theme)
        self.theme_menu.pack(anchor="w", padx=20, pady=5)

        # --- Signature Settings ---
        signature_frame = ctk.CTkFrame(self)
        signature_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=20, pady=20)
        
        ctk.CTkLabel(signature_frame, text="Signature Details", font=("Arial", 18, "bold")).pack(anchor="w", padx=20, pady=(10, 5))
        
        sig_grid = ctk.CTkFrame(signature_frame, fg_color="transparent")
        sig_grid.pack(fill="x", padx=20, pady=5)
        
        # Name
        ctk.CTkLabel(sig_grid, text="Name:").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.name_entry = ctk.CTkEntry(sig_grid, width=250)
        self.name_entry.grid(row=0, column=1, sticky="w", padx=5, pady=5)
        
        # Phone
        ctk.CTkLabel(sig_grid, text="Phone Number:").grid(row=0, column=2, sticky="w", padx=20, pady=5)
        self.phone_entry = ctk.CTkEntry(sig_grid, width=250)
        self.phone_entry.grid(row=0, column=3, sticky="w", padx=5, pady=5)

        # GitHub
        ctk.CTkLabel(sig_grid, text="GitHub Link:").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        self.github_entry = ctk.CTkEntry(sig_grid, width=250)
        self.github_entry.grid(row=1, column=1, sticky="w", padx=5, pady=5)

        # LinkedIn
        ctk.CTkLabel(sig_grid, text="LinkedIn Link:").grid(row=1, column=2, sticky="w", padx=20, pady=5)
        self.linkedin_entry = ctk.CTkEntry(sig_grid, width=250)
        self.linkedin_entry.grid(row=1, column=3, sticky="w", padx=5, pady=5)

        # --- Save Button ---
        self.save_btn = ctk.CTkButton(self, text="Save All Settings", command=self._save_settings, width=200, height=40)
        self.save_btn.grid(row=2, column=0, columnspan=2, pady=20)

    def _load_settings(self):
        self.email_entry.insert(0, self.settings.get("sender_email", ""))
        self.password_entry.insert(0, self.settings.get("app_password", ""))
        self.resume_path_var.set(self.settings.get("default_resume", ""))
        self.subject_entry.insert(0, self.settings.get("default_subject", ""))
        self.delay_var.set(str(self.settings.get("email_delay", 30)))
        self.name_entry.insert(0, self.settings.get("signature_name", ""))
        self.phone_entry.insert(0, self.settings.get("signature_phone", ""))
        self.github_entry.insert(0, self.settings.get("signature_github", ""))
        self.linkedin_entry.insert(0, self.settings.get("signature_linkedin", ""))
        
        theme = self.settings.get("theme", "System")
        self.theme_var.set(theme)
        ctk.set_appearance_mode(theme)

    def _browse_resume(self):
        path = filedialog.askopenfilename(initialdir=os.path.expanduser("~"), filetypes=[("PDF Files", "*.pdf")])
        if path:
            self.resume_path_var.set(path)

    def _change_theme(self, new_theme):
        ctk.set_appearance_mode(new_theme)
        
    def _test_connection(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not email or not password:
            messagebox.showerror("Error", "Please enter both Email and App Password to test.")
            return
            
        self.test_btn.configure(state="disabled", text="Testing...")
        
        def test_task():
            service = EmailService(email, password)
            success, msg = service.test_connection()
            self.after(0, self._on_test_complete, success, msg)
            
        threading.Thread(target=test_task, daemon=True).start()
        
    def _on_test_complete(self, success, msg):
        self.test_btn.configure(state="normal", text="Test Connection")
        if success:
            messagebox.showinfo("Success", "Connection successful! Credentials are correct.")
        else:
            messagebox.showerror("Failed", f"Connection failed: {msg}")

    def _save_settings(self):
        self.settings.set("sender_email", self.email_entry.get().strip())
        self.settings.set("app_password", self.password_entry.get().strip())
        self.settings.set("default_resume", self.resume_path_var.get().strip())
        self.settings.set("default_subject", self.subject_entry.get().strip())
        self.settings.set("email_delay", int(self.delay_var.get()))
        self.settings.set("theme", self.theme_var.get())
        self.settings.set("signature_name", self.name_entry.get().strip())
        self.settings.set("signature_phone", self.phone_entry.get().strip())
        self.settings.set("signature_github", self.github_entry.get().strip())
        self.settings.set("signature_linkedin", self.linkedin_entry.get().strip())
        
        if self.settings.save_settings():
            messagebox.showinfo("Success", "Settings saved successfully.")
        else:
            messagebox.showerror("Error", "Failed to save settings.")
