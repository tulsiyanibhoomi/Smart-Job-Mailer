import customtkinter as ctk

class ProgressDialog(ctk.CTkToplevel):
    """Dialog window to show progress for Bulk and Quick Send."""
    
    def __init__(self, master, total_count, **kwargs):
        super().__init__(master, **kwargs)
        
        self.title("Sending Emails...")
        # Window size
        width = 450
        height = 250
        
        self.resizable(False, False)
        self.attributes("-topmost", True)
        
        # Center the window
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.geometry(f"{width}x{height}+{x}+{y}")
        
        self.total_count = total_count
        self.sent_count = 0
        self.failed_count = 0
        self.is_cancelled = False
        
        self.protocol("WM_DELETE_WINDOW", self._on_cancel) # Handle X button
        
        self._create_widgets()
        
        self.focus()
        self.grab_set()

    def _create_widgets(self):
        # Current status label
        self.status_label = ctk.CTkLabel(self, text="Starting...", font=("Arial", 14, "bold"))
        self.status_label.pack(pady=(20, 10))
        
        # Progress Bar
        self.progress_bar = ctk.CTkProgressBar(self, width=350)
        self.progress_bar.pack(pady=10)
        self.progress_bar.set(0)
        
        # Stats Frame
        stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        stats_frame.pack(fill="x", padx=40, pady=10)
        
        self.sent_label = ctk.CTkLabel(stats_frame, text="Sent: 0", text_color="#28a745")
        self.sent_label.pack(side="left")
        
        self.failed_label = ctk.CTkLabel(stats_frame, text="Failed: 0", text_color="#dc3545")
        self.failed_label.pack(side="right")
        
        self.remaining_label = ctk.CTkLabel(stats_frame, text=f"Remaining: {self.total_count}")
        self.remaining_label.pack(side="top")
        
        # Cancel Button
        self.cancel_btn = ctk.CTkButton(self, text="Cancel", fg_color="transparent", border_width=1, text_color=("gray10", "#DCE4EE"), command=self._on_cancel)
        self.cancel_btn.pack(pady=(10, 20))

    def update_progress(self, recipient, success):
        """Updates the progress dialog state."""
        if self.is_cancelled:
            return
            
        if success:
            self.sent_count += 1
        else:
            self.failed_count += 1
            
        current = self.sent_count + self.failed_count
        remaining = self.total_count - current
        
        # Update progress bar (0 to 1)
        progress = current / self.total_count if self.total_count > 0 else 1
        self.progress_bar.set(progress)
        
        # Update labels
        self.status_label.configure(text=f"Sending to: {recipient}...")
        self.sent_label.configure(text=f"Sent: {self.sent_count}")
        self.failed_label.configure(text=f"Failed: {self.failed_count}")
        self.remaining_label.configure(text=f"Remaining: {remaining}")
        
        if current >= self.total_count:
            self.status_label.configure(text="Finished!")
            self.cancel_btn.configure(text="Close")
            
        self.update()

    def set_status(self, status_text):
        """Sets a custom status text."""
        self.status_label.configure(text=status_text)
        self.update()

    def _on_cancel(self):
        self.is_cancelled = True
        self.status_label.configure(text="Cancelling... Please wait.")
        self.cancel_btn.configure(state="disabled")
        self.update()
        
        # If already finished, just close
        if self.sent_count + self.failed_count >= self.total_count:
            self.destroy()

    def wait_for_close(self):
        """Wait until the window is destroyed."""
        self.master.wait_window(self)
