import io
import os
import fitz
import docx
import pandas as pd

def _read_pdf(file_bytes):
    """Extracts text from a PDF file using PyMuPDF."""
    if fitz is None:
        return "Error: PyMuPDF (fitz) not installed."
    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        text = ""
        for page in doc:
            text += page.get_text()
        return text
    except Exception as e:
        return f"Error reading PDF: {str(e)}"

def _read_docx(file_bytes):
    """Extracts text from a DOCX file using python-docx."""
    if docx is None:
        return "Error: python-docx not installed."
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
            # If it's a file object, we might need to seek back if we read it multiple times, 
            # but usually we only read once here.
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
                # Fallback to latin-1 if utf-8 fails
                return content.decode('latin-1')
    except Exception as e:
        return f"Error reading file: {str(e)}"

def load_hcc_codes(file_path):
    """Loads the HCC relevant codes from CSV."""
    if not os.path.exists(file_path):
        return pd.DataFrame()
    return pd.read_csv(file_path)
