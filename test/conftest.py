import pytest
import pandas as pd
import os
import sys

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

@pytest.fixture
def sample_hcc_df():
    data = {
        'ICD-10-CM Codes': ['E119', 'I10', 'E669', 'Z0000'],
        'Description': [
            'Type 2 diabetes mellitus without complications',
            'Essential (primary) hypertension',
            'Obesity, unspecified',
            'Encounter for general adult medical examination without abnormal findings'
        ]
    }
    return pd.DataFrame(data)

@pytest.fixture
def sample_clinical_note():
    return """
    Subjective: Patient presents for follow up.
    Objective: BP 120/80.
    Assessment & Plan:
    1. Type 2 diabetes mellitus without complications (E11.9): Continue metformin.
    2. Essential (primary) hypertension (I10): Continue lisinopril.
    3. Obesity (E66.9): Counseled on diet.
    """

@pytest.fixture
def temp_hcc_csv(tmp_path, sample_hcc_df):
    csv_path = tmp_path / "HCC_relevant_codes.csv"
    sample_hcc_df.to_csv(csv_path, index=False)
    return str(csv_path)
