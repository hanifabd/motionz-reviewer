import tkinter as tk
from tkinter import ttk

class Navbar(ttk.Frame):
    """Modular Navbar Component with Self-Contained Styling"""
    def __init__(self, parent, title_text, about_callback):
        # 1. Setup styles before calling super().__init__
        self._setup_styles()
        
        # 2. Initialize the Frame with the custom style
        super().__init__(parent, padding="10 10", style="Navbar.TFrame")
        
        # Title (Left)
        header_label = ttk.Label(self, style="Navbar.TLabel", text=title_text)
        header_label.pack(side="left", padx=10)
        
        # About Button (Right)
        about_btn = ttk.Button(
            self, 
            text="About Developer", 
            style="Navbar.TButton", 
            command=about_callback
        )
        about_btn.pack(side="right", padx=10)

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use('alt')
            
        style.configure("Navbar.TFrame", background="#dadada")
        style.configure("Navbar.TLabel", background="#dadada", font=("Arial", 12, "bold"), foreground="black")
        style.configure("Navbar.TButton", cursor="hand2")