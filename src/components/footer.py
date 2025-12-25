import tkinter as tk
from tkinter import ttk

class Footer(ttk.Frame):
    """Modular Footer Component to show status and file path"""
    def __init__(self, parent):
        self._setup_styles()
        super().__init__(parent, padding="5 2 5 2", style="Footer.TFrame")
        
        # Left side: Current File Path
        self.path_var = tk.StringVar(value="No file loaded")
        self.path_label = ttk.Label(
            self, 
            textvariable=self.path_var, 
            style="Footer.TLabel",
            font=("Segoe UI", 8)
        )
        self.path_label.pack(side="left", padx=5)

        # Right side: Version/Status
        ttk.Label(
            self, 
            text="v0.0.1 | Secure Audit Trail", 
            style="Footer.TLabel",
            font=("Segoe UI", 8, "italic")
        ).pack(side="right", padx=5)

    def set_path(self, path):
        if path:
            # Show only the last 60 characters if path is too long
            display_path = (path[:60] + '...') if len(path) > 60 else path
            self.path_var.set(f"📍 {display_path}")

    def _setup_styles(self):
        style = ttk.Style()
        style.configure("Footer.TFrame", background="#e1e1e1")
        style.configure("Footer.TLabel", background="#e1e1e1", foreground="#666666")