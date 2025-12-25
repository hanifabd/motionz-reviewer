import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import ctypes
import sys
import subprocess
import platform
from src.components.navbar import Navbar
from src.components.footer import Footer
from src.helper.pdf_helper import extract_pdf_metadata
from src.helper.reviewer_helper import StagedReview

try:
    # We assign a unique "App User Model ID" to this process.
    # This tells Windows: "Don't treat this as generic Python; treat it as Motionz App."
    my_appid = 'motionz.document.reviewer.v1' 
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(my_appid)
except Exception as e:
    print(f"Taskbar fix failed: {e}")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Motionz - Multi-Level Reviewer")
        self.geometry("900x100") 
        self.minsize(900, 1)
        self.current_file = None
        self.reviewer_service = StagedReview()
        
        try:
            base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
            ico_path = os.path.join(base_path, "assets", "icons", "motionz.ico")
            png_path = os.path.join(base_path, "assets", "icons", "motionz.png")

            # 1. Title Bar (Needs .ico)
            if os.path.exists(ico_path):
                self.iconbitmap(ico_path)

            # 2. Taskbar (Needs PNG for PhotoImage to work)
            if os.path.exists(png_path):
                self.app_icon = tk.PhotoImage(file=png_path)
                self.wm_iconphoto(True, self.app_icon)
        except Exception as e:
            print(f"Icon Error: {e}")

        # Navbar
        self.navbar = Navbar(self, "MOTIONZ", self.show_about_info)
        self.navbar.pack(side="top", fill="x")

        # Footer
        self.footer = Footer(self)
        self.footer.pack(side="bottom", fill="x")
        
        self.container = ttk.Frame(self, padding="20")
        self.container.pack(fill="both", expand=True)

        self._build_content_ui()
        
        self.update_idletasks()
        self.geometry("") # Adaptive height

    def _build_content_ui(self):
        # --- SECTION 1: LOAD ---
        ttk.Label(self.container, text="STEP 1: LOAD DOCUMENT", font=("Arial", 10, "bold")).pack(anchor="w")
        
        # Main Action Button
        ttk.Button(self.container, text="📂 Load PDF File", command=self.load_pdf).pack(fill="x", pady=(5, 15))

        # --- SECTION 2: MENU BUTTONS (In One Row) ---
        ttk.Label(self.container, text="STEP 2: ACTIONS", font=("Arial", 10, "bold")).pack(anchor="w")
        
        menu_bar_row = ttk.Frame(self.container)
        menu_bar_row.pack(fill="x", pady=5)

        # Creator Toggle (Left Side of Row)
        self.creator_toggle_btn = ttk.Button(
            menu_bar_row, 
            text="➕ Add Creator", 
            command=self.toggle_creator_menu
        )
        self.creator_toggle_btn.pack(side="left", expand=True, fill="x", padx=(0, 2))

        # Reviewer Toggle (Right Side of Row)
        self.review_toggle_btn = ttk.Button(
            menu_bar_row, 
            text="✍️ Sign & Approve", 
            command=self.toggle_review_menu
        )
        self.review_toggle_btn.pack(side="left", expand=True, fill="x", padx=(2, 0))

        # --- SECTION 3: EXPANDABLE CONTENT ---
        # These are hidden by default and appear below the buttons when clicked
        self.creator_frame = ttk.LabelFrame(self.container, text=" 🖋️ Initialize Creator (Level 0) ", padding="10")
        self._build_creator_inputs()

        self.approve_frame = ttk.LabelFrame(self.container, text=" ✅ Tiered Review Signature ", padding="10")
        self._build_reviewer_inputs()

        # --- SECTION 4: METADATA VIEW ---
        ttk.Label(self.container, text="DOCUMENT LOGS", font=("Arial", 9, "bold")).pack(anchor="w", pady=(15, 0))
        self.meta_text = tk.Text(self.container, height=20, wrap="word", bg="#f9f9f9", font=("Consolas", 10))
        self.meta_text.pack(fill="x", pady=5)
        self.meta_text.config(state="disabled")

        # --- SECTION 5: OPEN FILE LOCATION BUTTON ---
        self.open_dir_btn = ttk.Button(
            self.container, 
            text="📂 Open File Location", 
            command=self.open_file_folder,
            state="disabled" # Disabled until a file is loaded
        )
        self.open_dir_btn.pack(pady=5, anchor="e") # Align to the right (east)

    def _build_creator_inputs(self):
        ttk.Label(self.creator_frame, text="Creator Name:").pack(anchor="w")
        self.c_name = ttk.Entry(self.creator_frame)
        self.c_name.pack(fill="x")
        
        ttk.Label(self.creator_frame, text="Creator Position:").pack(anchor="w")
        self.c_pos = ttk.Entry(self.creator_frame)
        self.c_pos.pack(fill="x")
        
        # CHANGED: Added fill="x" to make it full width
        ttk.Button(
            self.creator_frame, 
            text="🛠️Set Creator", 
            command=self.action_add_creator
        ).pack(pady=10, fill="x") # <--- Add fill="x" here

        # The "Show Created File" button (hidden initially)
        self.show_created_btn = ttk.Button(
            self.creator_frame, 
            text="🔍 Show Initialized File in Folder", 
            command=self.open_file_folder
        )

    def _build_reviewer_inputs(self):
        ttk.Label(self.approve_frame, text="Reviewer Name:").pack(anchor="w")
        self.r_name = ttk.Entry(self.approve_frame); self.r_name.pack(fill="x")
        ttk.Label(self.approve_frame, text="Reviewer Position:").pack(anchor="w")
        self.r_pos = ttk.Entry(self.approve_frame); self.r_pos.pack(fill="x")
        ttk.Label(self.approve_frame, text="Level (1, 2, 3...):").pack(anchor="w")
        self.r_level = ttk.Entry(self.approve_frame); self.r_level.insert(0, "1"); self.r_level.pack(fill="x")
        ttk.Button(self.approve_frame, text="✍️ Sign Document", command=self.action_approve).pack(pady=10, fill="x")
        # The "Show Signed File" button (hidden initially)
        self.show_signed_btn = ttk.Button(
            self.approve_frame, 
            text="🔍 Show Signed File in Folder", 
            command=self.open_file_folder
        )

    # --- TOGGLE LOGIC ---
    def toggle_creator_menu(self):
        if self.creator_frame.winfo_viewable():
            self.creator_frame.pack_forget()
        else:
            self.approve_frame.pack_forget() # Close Review menu
            self.creator_frame.pack(fill="x", pady=10, after=self.creator_toggle_btn.master)
        self.update_geometry()

    def toggle_review_menu(self):
        if self.approve_frame.winfo_viewable():
            self.approve_frame.pack_forget()
        else:
            self.creator_frame.pack_forget() # Close Creator menu
            self.approve_frame.pack(fill="x", pady=10, after=self.review_toggle_btn.master)
        self.update_geometry()

    # --- ACTIONS ---
    def load_pdf(self):
        file = filedialog.askopenfilename(filetypes=[("PDF Files", "*.pdf")])
        if file:
            self.current_file = file
            self.footer.set_path(file)
            
            metadata = extract_pdf_metadata(file)
            self.update_display(metadata)

            # If 'Creator' is missing, emphasize the "Add Creator" button
            if "Creator" not in metadata:
                self.review_toggle_btn.config(state="disabled")
                self.creator_toggle_btn.config(style="Accent.TButton") # If you have an accent style
            else:
                self.review_toggle_btn.config(state="normal")

            self.show_created_btn.pack_forget()
            self.show_signed_btn.pack_forget()
            self.update_geometry()

    def action_add_creator(self):
        if not self.current_file:
            return messagebox.showwarning("Warning", "Load a PDF first!")
            
        # --- AUDIT CHECK: Prevent duplicate initialization ---
        metadata = extract_pdf_metadata(self.current_file)
        if "Creator" in metadata:
            messagebox.showerror(
                "Audit Violation", 
                "This document is already initialized.\n\n"
                "You cannot add a Creator to a document that already has an identity. "
                "Please proceed to 'Sign & Approve' (Level 1)."
            )
            return
        # ---------------------------------------------------

        try:
            # Validate inputs aren't empty
            if not self.c_name.get().strip() or not self.c_pos.get().strip():
                return messagebox.showwarning("Input Required", "Please enter both Name and Position.")

            output = self.reviewer_service.add_creator(
                self.current_file, 
                self.c_name.get(), 
                self.c_pos.get()
            )
            self._finalize_action(output, "Document Initialized (Level 0)!")
            
            # Show the folder button specifically in the Creator menu
            self.show_created_btn.pack(fill="x", pady=5)
            
            # Re-enable the Approve button now that Level 0 exists
            self.review_toggle_btn.config(state="normal")
            
            self.update_geometry()
            
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def action_approve(self):
        if not self.current_file:
            return messagebox.showwarning("Warning", "Load a PDF first!")
        
        try:
            # Generate the signed file via the helper
            output = self.reviewer_service.sign_pdf(
                self.current_file, 
                self.r_name.get(), 
                self.r_pos.get(), 
                self.r_level.get()
            )
            
            # Finalize the display
            self._finalize_action(output, "Level Signed Successfully!")
            
            # Show the "Show Signed File" button now that signing is done
            self.show_signed_btn.pack(fill="x", pady=5)
            self.update_geometry()
            
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _finalize_action(self, path, msg):
        messagebox.showinfo("Success", msg)
        self.current_file = path
        self.footer.set_path(path)
        self.update_display(extract_pdf_metadata(path))

    def update_display(self, text):
        self.meta_text.config(state="normal")
        self.meta_text.delete("1.0", tk.END); self.meta_text.insert(tk.END, text)
        line_count = int(self.meta_text.index('end-1c').split('.')[0])
        self.meta_text.config(height=min(20, 20))
        self.meta_text.config(state="disabled")
        # Enable the folder button now that we have a file path
        if self.current_file:
            self.open_dir_btn.config(state="normal")
            
        self.update_geometry()

    def update_geometry(self):
        self.update_idletasks()
        self.geometry("")

    def show_about_info(self):
        about_text = (
            "MOTIONZ DOCUMENT REVIEWER\n"
            "Version 0.0.1\n"
            "---------------------------\n"
            "Developed by: Hanif Yuli Abdillah P\n\n"
            "CORE FEATURES:\n"
            "• SHA-256 Digital Fingerprinting\n"
            "• Sequential Tiered Approval (1→2→3)\n"
            "• Hardware Accountability Tracking\n"
            "• Embedded Metadata Audit Trail\n\n"
            "© 2025 All Rights Reserved."
        )
        messagebox.showinfo("About Motionz", about_text)

    def open_file_folder(self):
        """Opens the folder containing the current PDF in the system file explorer."""
        if not self.current_file:
            return

        # Get the directory path
        folder_path = os.path.dirname(os.path.abspath(self.current_file))
        
        try:
            if platform.system() == "Windows":
                # On Windows, this opens explorer and selects the file
                subprocess.run(['explorer', '/select,', os.path.normpath(self.current_file)])
            elif platform.system() == "Darwin":  # macOS
                subprocess.run(['open', '-R', self.current_file])
            else:  # Linux
                subprocess.run(['xdg-open', folder_path])
        except Exception as e:
            messagebox.showerror("Error", f"Could not open folder: {e}")