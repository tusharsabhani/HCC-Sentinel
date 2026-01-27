import re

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
