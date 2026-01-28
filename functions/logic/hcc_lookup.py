import re

def find_hcc_codes_in_text(text, hcc_list):
    """
    Scans text for any ICD-10 codes found in the HCC reference list using regex.
    Returns a list of matching condition objects (name and code from CSV).
    """
    if not hcc_list:
        return []

    # Map codes to descriptions
    code_to_desc = {row['ICD-10-CM Codes']: row['Description'] for row in hcc_list}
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
