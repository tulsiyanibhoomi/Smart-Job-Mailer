import customtkinter as ctk
from app.utils.constants import WINDOW_TITLE

class PreviewDialog(ctk.CTkToplevel):
    """Dialog window to preview the email before sending."""
    
    def __init__(self, master, recipient, subject, body, attachments=None, **kwargs):
        super().__init__(master, **kwargs)
        
        self.title(f"{WINDOW_TITLE} - Email Preview")
        # Window size
        width = 700
        height = 600
        
        self.minsize(600, 500)
        self.attributes("-topmost", True)

        # Center the window
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        x = (screen_width - width) // 2
        y = (screen_height - height) // 2

        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self.result = False # True if user clicked Send, False if Cancel
        
        self._create_widgets(recipient, subject, body, attachments)
        
        # Ensure it grabs focus
        self.focus()
        self.grab_set()

    def _create_widgets(self, recipient, subject, body, attachments):
        # Header Info
        header_frame = ctk.CTkFrame(self)
        header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(header_frame, text="To:", font=("Arial", 14, "bold")).grid(row=0, column=0, padx=10, pady=5, sticky="e")
        ctk.CTkLabel(header_frame, text=recipient, font=("Arial", 14)).grid(row=0, column=1, padx=10, pady=5, sticky="w")
        
        ctk.CTkLabel(header_frame, text="Subject:", font=("Arial", 14, "bold")).grid(row=1, column=0, padx=10, pady=5, sticky="e")
        ctk.CTkLabel(header_frame, text=subject, font=("Arial", 14), wraplength=500).grid(row=1, column=1, padx=10, pady=5, sticky="w")
        
        # Attachments
        if attachments:
            att_text = ", ".join([att.split("/")[-1].split("\\")[-1] for att in attachments if att])
            ctk.CTkLabel(header_frame, text="Attachments:", font=("Arial", 14, "bold")).grid(row=2, column=0, padx=10, pady=5, sticky="e")
            ctk.CTkLabel(header_frame, text=att_text, font=("Arial", 14), text_color="gray").grid(row=2, column=1, padx=10, pady=5, sticky="w")
        
        # Body
        body_frame = ctk.CTkFrame(self)
        body_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        ctk.CTkLabel(body_frame, text="Email Body:", font=("Arial", 14, "bold")).pack(anchor="w", padx=10, pady=5)
        
        body_textbox = ctk.CTkTextbox(body_frame, font=("Arial", 14))
        body_textbox.pack(fill="both", expand=True, padx=10, pady=10)
        body_textbox.insert("0.0", body)
        body_textbox.configure(state="disabled") # Read-only
        
        # Buttons
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.pack(fill="x", padx=20, pady=(0, 20))
        
        cancel_btn = ctk.CTkButton(button_frame, text="Cancel", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"), command=self._on_cancel)
        cancel_btn.pack(side="left", expand=True, padx=10)
        
        send_btn = ctk.CTkButton(button_frame, text="Confirm & Send", command=self._on_send)
        send_btn.pack(side="right", expand=True, padx=10)

    def _on_cancel(self):
        self.result = False
        self.destroy()
        
    def _on_send(self):
        self.result = True
        self.destroy()
        
    def get_result(self):
        """Returns True if user clicked Send, False otherwise."""
        self.master.wait_window(self)
        return self.result
