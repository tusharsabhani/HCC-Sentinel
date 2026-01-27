import io
import os
import csv
import docx
from pypdf import PdfReader

def _read_pdf(file_bytes):
    """Extracts text from a PDF file using pypdf (lightweight)."""
    try:
        reader = PdfReader(io.BytesIO(file_bytes))
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""
            text += "\n"
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def _read_docx(file_bytes):
    """Extracts text from a DOCX file using python-docx."""
    try:
        doc = docx.Document(io.BytesIO(file_bytes))
        return "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        return f"Error reading DOCX: {str(e)}"

def read_text_file(file_obj, filename=None):
    """Reads content from an uploaded file object or path, supporting PDF and DOCX."""
    try:
        # Determine filename if not provided
        if filename is None:
            if hasattr(file_obj, 'name'):
                filename = file_obj.name
            elif isinstance(file_obj, str):
                filename = file_obj

        # Read content
        if hasattr(file_obj, 'read'):
            content = file_obj.read()
        else:
            with open(file_obj, 'rb') as f:
                content = f.read()

        # Process based on extension
        ext = os.path.splitext(filename)[1].lower() if filename else ""
        
        if ext == '.pdf':
            return _read_pdf(content)
        elif ext == '.docx':
            return _read_docx(content)
        else:
            # Default to text
            try:
                if isinstance(content, bytes):
                    return content.decode('utf-8')
                return content
            except UnicodeDecodeError:
                return content.decode('latin-1')
    except Exception as e:
        return f"Error reading file: {str(e)}"

def load_hcc_codes(file_path):
    """Loads the HCC relevant codes from CSV using built-in csv module."""
    codes = []
    if not os.path.exists(file_path):
        return codes
    
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                codes.append(row)
    except Exception as e:
        print(f"Error loading HCC codes: {e}")
        
    return codes
