from pypdf import PdfReader
import json

def extract_pdf_metadata(file_path):
    """
    Reads a PDF and returns a formatted string of its standard 
    metadata and any custom 'Review-History' audit trails.
    """
    try:
        reader = PdfReader(file_path)
        meta = reader.metadata
        
        info = [
            f"FILE: {file_path.split('/')[-1]}",
            f"PAGES: {len(reader.pages)}",
            "-" * 40
        ]
        
        if meta:
            for key, value in meta.items():
                # Clean the key (remove the / prefix)
                clean_key = key.replace('/', '').upper()
                
                # Check if this is your custom Review-History JSON
                if clean_key == "REVIEW-HISTORY":
                    info.append("\n--------- REVIEW TRAIL DETECTED ---------")
                    try:
                        # Parse the JSON string to make it pretty
                        history_data = json.loads(value)
                        formatted_history = json.dumps(history_data, indent=4)
                        info.append(formatted_history)
                    except:
                        info.append(f"History Data: {value}")
                    info.append("-" * 40 + "\n")
                else:
                    # Standard metadata (Author, Creator, etc.)
                    info.append(f"{clean_key}: {value}")
        else:
            info.append("No metadata found.")
            
        return "\n".join(info)
        
    except Exception as e:
        # This error will be caught by the messagebox in main.py
        raise Exception(f"Error processing PDF: {str(e)}")