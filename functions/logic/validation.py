def validate_hcc_relevance(extracted_conditions, hcc_list):
    """
    Checks extracted conditions against the HCC reference list by ICD-10 code.
    Returns the original condition objects if their code is found in the HCC list.
    """
    if not hcc_list or not extracted_conditions:
        return []
    
    # Store HCC codes in a set for O(1) lookup
    hcc_codes_set = {str(row['ICD-10-CM Codes']).strip() for row in hcc_list}
    
    matches = []
    for cond in extracted_conditions:
        # Normalize code: remove dots and whitespace
        raw_code = cond.get("icd_10_code", "")
        normalized_code = raw_code.replace(".", "").strip()
        
        if normalized_code in hcc_codes_set:
            matches.append(cond)
            
    return matches
