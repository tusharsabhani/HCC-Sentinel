import os
import pandas as pd
import re

def read_text_file(file_obj):
    """Reads content from an uploaded file object."""
    try:
        return file_obj.read().decode('utf-8')
    except Exception as e:
        return f"Error reading file: {str(e)}"

def extract_assessment_plan(text):
    """
    Extracted from PDF: Conditions are always listed under Assessment/Plan section.
    TODO: Implement advanced section extraction.
    Currently using a simple regex/delimiter approach.
    """
    # Look for "Assessment" or "Assessment & Plan" or "Plan"
    pattern = re.compile(r'(assessment\s*&\s*plan|assessment|plan).*', re.IGNORECASE | re.DOTALL)
    match = pattern.search(text)
    if match:
        return match.group(0)
    return text  # Return full text if section not clearly found

def load_hcc_codes(file_path):
    """Loads the HCC relevant codes from CSV."""
    if not os.path.exists(file_path):
        return pd.DataFrame()
    return pd.read_csv(file_path)

def validate_hcc_relevance(extracted_conditions, hcc_df):
    """
    Checks extracted conditions against the HCC reference dataframe by ICD-10 code.
    Returns the original condition objects if their code is found in the HCC list.
    """
    if hcc_df.empty or not extracted_conditions:
        return []
    
    # Store HCC codes in a set for O(1) lookup
    hcc_codes_set = set(hcc_df['ICD-10-CM Codes'].astype(str).str.strip().tolist())
    
    matches = []
    for cond in extracted_conditions:
        # Normalize code: remove dots and whitespace
        raw_code = cond.get("icd_10_code", "")
        normalized_code = raw_code.replace(".", "").strip()
        
        if normalized_code in hcc_codes_set:
            matches.append(cond)
            
    return matches

def find_hcc_codes_in_text(text, hcc_df):
    """
    Scans text for any ICD-10 codes found in the HCC reference CSV using regex.
    Returns a list of matching condition objects (name and code from CSV).
    """
    if hcc_df.empty:
        return []

    # Map codes to descriptions
    code_to_desc = hcc_df.set_index('ICD-10-CM Codes')['Description'].to_dict()
    hcc_codes = list(code_to_desc.keys())
    
    # Create a giant regex pattern for all HCC codes
    # We sort by length descending to match longer codes first
    hcc_codes.sort(key=len, reverse=True)
    pattern = r'\b(' + '|'.join(map(re.escape, hcc_codes)) + r')\b'
    
    matches = []
    found_codes = set()
    
    # Find all matches in text
    for match in re.finditer(pattern, text, re.IGNORECASE):
        code = match.group(1).upper()
        if code not in found_codes:
            matches.append({
                "condition_name": code_to_desc.get(code, "Unknown"),
                "icd_10_code": code
            })
            found_codes.add(code)
            
    return matches
