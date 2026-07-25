import customtkinter as ctk
from app.utils.constants import WINDOW_TITLE, WINDOW_SIZE, WINDOW_MIN_SIZE
from app.ui.tabs.single_email_tab import SingleEmailTab
from app.ui.tabs.quick_send_tab import QuickSendTab
from app.ui.tabs.bulk_send_tab import BulkSendTab
from app.ui.tabs.settings_tab import SettingsTab
from app.ui.tabs.logs_tab import LogsTab

class MainWindow(ctk.CTk):
    def __init__(self, settings_manager, db_manager):
        super().__init__()
        
        self.settings = settings_manager
        self.db = db_manager
        
        # Configure window
        self.title(WINDOW_TITLE)
        # Set window size
        width, height = map(int, WINDOW_SIZE.split("x"))
        
        # Get screen dimensions
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        
        # Calculate center position
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        # Set size and position
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.minsize(*WINDOW_MIN_SIZE)
        
        # Configure appearance from settings
        ctk.set_appearance_mode(self.settings.get("theme", "System"))
        ctk.set_default_color_theme("blue")
        
        # Create UI
        self._create_sidebar()
        self._create_main_frame()
        self._init_tabs()
        
        # Select default tab
        self.select_tab("single_email")

    def _create_sidebar(self):
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.pack(side="left", fill="y")
        
        # Logo / Title
        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Smart Job\nMailer", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.pack(padx=20, pady=(20, 30))
        
        # Navigation Buttons
        self.nav_buttons = {}
        
        def create_nav_btn(name, tab_name):
            btn = ctk.CTkButton(self.sidebar_frame, text=name, fg_color="transparent", text_color=("gray10", "gray90"),
                                hover_color=("gray70", "gray30"), anchor="w",
                                command=lambda: self.select_tab(tab_name))
            btn.pack(padx=10, pady=5, fill="x")
            self.nav_buttons[tab_name] = btn
            
        create_nav_btn("Single Email", "single_email")
        create_nav_btn("Quick Send", "quick_send")
        create_nav_btn("Bulk Send", "bulk_send")
        create_nav_btn("Logs", "logs")
        create_nav_btn("Settings", "settings")
        
        # Theme Switcher at bottom
        self.theme_label = ctk.CTkLabel(self.sidebar_frame, text="Appearance Mode", anchor="w")
        self.theme_label.pack(padx=20, pady=(10, 0), side="bottom")
        
        self.theme_menu = ctk.CTkOptionMenu(self.sidebar_frame, values=["System", "Light", "Dark"], command=self.change_theme)
        self.theme_menu.pack(padx=20, pady=(0, 20), side="bottom")
        self.theme_menu.set(self.settings.get("theme", "System"))

    def _create_main_frame(self):
        self.main_frame = ctk.CTkFrame(self, corner_radius=10)
        self.main_frame.pack(side="right", fill="both", expand=True, padx=20, pady=20)
        
        # To hold the currently active tab
        self.current_tab_frame = None

    def _init_tabs(self):
        # Pre-initialize tabs to keep state
        self.tabs = {
            "single_email": SingleEmailTab(self.main_frame, self.settings, self.db),
            "quick_send": QuickSendTab(self.main_frame, self.settings, self.db),
            "bulk_send": BulkSendTab(self.main_frame, self.settings, self.db),
            "settings": SettingsTab(self.main_frame, self.settings),
            "logs": LogsTab(self.main_frame, self.db)
        }

    def select_tab(self, tab_name):
        # Update button colors
        for name, btn in self.nav_buttons.items():
            if name == tab_name:
                btn.configure(fg_color=("gray75", "gray25"))
            else:
                btn.configure(fg_color="transparent")
                
        # Hide current tab
        if self.current_tab_frame is not None:
            self.current_tab_frame.pack_forget()
            
        # Show new tab
        self.current_tab_frame = self.tabs[tab_name]
        self.current_tab_frame.pack(fill="both", expand=True)
        
        # Special logic for some tabs
        if tab_name == "logs":
            self.tabs["logs"].load_logs()

    def change_theme(self, new_theme):
        ctk.set_appearance_mode(new_theme)
        self.settings.set("theme", new_theme)
