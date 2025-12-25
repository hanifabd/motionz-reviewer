import os, json, getpass, hashlib, platform, socket
from datetime import datetime
from pypdf import PdfReader, PdfWriter

class StagedReview:
    def __init__(self):
        self.history_key = "/Review-History"

    def _get_system_info(self):
        try: system_user = os.getlogin()
        except: system_user = getpass.getuser()
        return system_user, {
            "/ComputerName": socket.gethostname(),
            "/OS": f"{platform.system()} {platform.release()}"
        }

    def _calculate_hash(self, file_path):
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    def add_creator(self, input_pdf_path, creator_name, position):
        """Level 0: The original document creator."""
        reader = PdfReader(input_pdf_path)
        writer = PdfWriter()
        for page in reader.pages: writer.add_page(page)

        existing_meta = reader.metadata
        updated_meta = {k: v for k, v in existing_meta.items()} if existing_meta else {}
        
        sys_user, device = self._get_system_info()
        
        # Identity: Name - Position
        full_identity = f"{creator_name} - {position}"
        
        history = {
            "/Creator": {
                "/Name": full_identity,
                "/SystemUser": sys_user,
                "/Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "/Hash": self._calculate_hash(input_pdf_path),
                "/Device": device
            }
        }

        updated_meta[self.history_key] = json.dumps(history)
        writer.add_metadata(updated_meta)
        
        base, ext = os.path.splitext(input_pdf_path)
        output_path = f"{base}_ORIGINAL.pdf"
        with open(output_path, "wb") as f: writer.write(f)
        return output_path
    
    def sign_pdf(self, input_pdf_path, reviewer_name, reviewer_position, reviewer_level):
        try:
            current_lv = int(reviewer_level)
        except ValueError:
            raise Exception("Level must be a number (1, 2, 3...)")

        reader = PdfReader(input_pdf_path)
        writer = PdfWriter()
        for page in reader.pages: writer.add_page(page)

        existing_meta = reader.metadata
        updated_meta = {k: v for k, v in existing_meta.items()} if existing_meta else {}
        
        history = json.loads(updated_meta[self.history_key]) if self.history_key in updated_meta else {}

        # The Chain Check (1 -> 2 -> 3)
        if current_lv > 1:
            prev_lv_key = f"/Reviewer-{current_lv - 1}"
            if prev_lv_key not in history:
                raise Exception(f"Access Denied: Level {current_lv} requires Level {current_lv - 1} signature first.")
        
        if f"/Reviewer-{current_lv}" in history:
            raise Exception(f"Level {current_lv} has already signed.")

        # Combined Identity String
        full_identity = f"{reviewer_name} - {reviewer_position}"

        sys_user, device = self._get_system_info()
        history[f"/Reviewer-{current_lv}"] = {
            "/Reviewer": full_identity, # Store combined string
            "/SystemUser": sys_user,
            "/Date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "/Hash": self._calculate_hash(input_pdf_path),
            "/Device": device
        }

        updated_meta[self.history_key] = json.dumps(history)
        writer.add_metadata(updated_meta)
        
        base, ext = os.path.splitext(input_pdf_path)
        output_path = f"{base}_L{current_lv}{ext}"
        with open(output_path, "wb") as f: writer.write(f)
        return output_path