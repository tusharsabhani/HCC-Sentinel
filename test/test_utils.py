import pytest
import pandas as pd
import io
from src.utils import (
    read_text_file,
    extract_assessment_plan,
    load_hcc_codes,
    validate_hcc_relevance,
    find_hcc_codes_in_text
)

def test_read_text_file():
    content = b"Hello World"
    file_obj = io.BytesIO(content)
    assert read_text_file(file_obj) == "Hello World"

def test_extract_assessment_plan():
    text = "Intro content\nAssessment\nSome assessment details"
    assert "Assessment\nSome assessment details" in extract_assessment_plan(text)
    
    text2 = "Plan: do this"
    assert "Plan: do this" in extract_assessment_plan(text2)
    
    text3 = "No keywords here"
    assert extract_assessment_plan(text3) == text3

def test_load_hcc_codes(temp_hcc_csv):
    df = load_hcc_codes(temp_hcc_csv)
    assert not df.empty
    assert 'ICD-10-CM Codes' in df.columns

def test_validate_hcc_relevance(sample_hcc_df):
    extracted = [
        {"condition_name": "Diabetes", "icd_10_code": "E11.9"},
        {"condition_name": "Unknown", "icd_10_code": "X99.9"}
    ]
    matches = validate_hcc_relevance(extracted, sample_hcc_df)
    assert len(matches) == 1
    assert matches[0]["icd_10_code"] == "E11.9"

def test_find_hcc_codes_in_text(sample_hcc_df):
    text = "Patient has E119 and I10."
    matches = find_hcc_codes_in_text(text, sample_hcc_df)

    assert len(matches) == 2
    codes = [m['icd_10_code'] for m in matches]
    assert 'E119' in codes
    assert 'I10' in codes
