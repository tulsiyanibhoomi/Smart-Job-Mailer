import customtkinter as ctk
from tkinter import ttk, messagebox, filedialog
from app.data.excel_handler import ExcelHandler
from app.utils.logger import get_logger

logger = get_logger()

class LogsTab(ctk.CTkFrame):
    def __init__(self, master, db_manager, **kwargs):
        super().__init__(master, **kwargs)
        self.db = db_manager
        
        self._create_widgets()
        
    def _create_widgets(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        
        # --- Top Bar ---
        top_frame = ctk.CTkFrame(self, fg_color="transparent")
        top_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        
        ctk.CTkLabel(top_frame, text="Email Logs", font=("Arial", 20, "bold")).pack(side="left")
        
        btn_frame = ctk.CTkFrame(top_frame, fg_color="transparent")
        btn_frame.pack(side="right")
        
        ctk.CTkButton(btn_frame, text="Refresh", command=self.load_logs, width=100).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Export to Excel", command=self._export_logs, width=120).pack(side="left", padx=5)
        ctk.CTkButton(btn_frame, text="Clear Logs", command=self._clear_logs, width=100, fg_color="#dc3545", hover_color="#c82333").pack(side="left", padx=5)

        # --- Treeview for Logs ---
        tree_frame = ctk.CTkFrame(self)
        tree_frame.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        
        columns = ("ID", "Timestamp", "Email", "Company", "Role", "Status", "Error")
        self.tree = ttk.Treeview(tree_frame, columns=columns, show="headings")
        
        # Define headings
        for col in columns:
            self.tree.heading(col, text=col)
            
        # Define column widths
        self.tree.column("ID", width=50, stretch=False)
        self.tree.column("Timestamp", width=150, stretch=False)
        self.tree.column("Email", width=200)
        self.tree.column("Company", width=150)
        self.tree.column("Role", width=150)
        self.tree.column("Status", width=80, stretch=False)
        self.tree.column("Error", width=250)
        
        # Scrollbars
        y_scroll = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        x_scroll = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        
        y_scroll.pack(side="right", fill="y")
        x_scroll.pack(side="bottom", fill="x")
        self.tree.pack(side="left", fill="both", expand=True)
        
        # Add tag for coloring
        self.tree.tag_configure('Failed', foreground='#dc3545')
        self.tree.tag_configure('Sent', foreground='#28a745')

    def load_logs(self):
        """Loads logs from database into the treeview."""
        # Clear current items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        logs = self.db.get_logs()
        for log in logs:
            # log format: (id, timestamp, email, company, role, status, error)
            status = log[5]
            self.tree.insert("", "end", values=log, tags=(status,))
            
    def _export_logs(self):
        logs = self.db.get_logs()
        if not logs:
            messagebox.showinfo("Export", "No logs to export.")
            return
            
        filepath = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel Files", "*.xlsx")],
            title="Export Logs"
        )
        
        if filepath:
            success, msg = ExcelHandler.export_logs(logs, filepath)
            if success:
                messagebox.showinfo("Success", msg)
            else:
                messagebox.showerror("Error", msg)

    def _clear_logs(self):
        if messagebox.askyesno("Confirm", "Are you sure you want to clear all logs? This cannot be undone."):
            if self.db.clear_logs():
                self.load_logs()
                messagebox.showinfo("Success", "Logs cleared.")
            else:
                messagebox.showerror("Error", "Failed to clear logs.")
