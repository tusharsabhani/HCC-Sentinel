import pytest
from unittest.mock import AsyncMock, patch
from src.workflow import segment_node, extraction_node, validation_node, run_pipeline
from src.llm_service import ExtractionResult, MedicalCondition

@pytest.mark.asyncio
async def test_segment_node():
    state = {"raw_text": "Preface\nAssessment\n1. Diabetes", "processed_text": ""}
    new_state = await segment_node(state)
    assert "Assessment\n1. Diabetes" in new_state["processed_text"]

@pytest.mark.asyncio
async def test_extraction_node():
    state = {"processed_text": "Sample text", "extracted_conditions": []}
    mock_result = ExtractionResult(conditions=[MedicalCondition(condition_name="Diabetes", icd_10_code="E11.9")])
    
    with patch("src.workflow.extract_conditions_from_text", new_callable=AsyncMock) as mock_extract:
        mock_extract.return_value = mock_result
        new_state = await extraction_node(state)
        assert len(new_state["extracted_conditions"]) == 1
        assert new_state["extracted_conditions"][0]["icd_10_code"] == "E11.9"

@pytest.mark.asyncio
async def test_validation_node(temp_hcc_csv):
    state = {
        "hcc_reference_path": temp_hcc_csv,
        "extracted_conditions": [{"condition_name": "Diabetes", "icd_10_code": "E11.9"}],
        "processed_text": "Patient has I10.",
        "hcc_matches": [],
        "regex_matches": []
    }
    new_state = await validation_node(state)
    assert len(new_state["hcc_matches"]) == 1
    assert len(new_state["regex_matches"]) == 1
    assert new_state["regex_matches"][0]["icd_10_code"] == "I10"

@pytest.mark.asyncio
async def test_run_pipeline(temp_hcc_csv):
    text = "Assessment\n1. Diabetes (E119)"
    mock_result = ExtractionResult(conditions=[MedicalCondition(condition_name="Diabetes", icd_10_code="E11.9")])
    
    with patch("src.workflow.extract_conditions_from_text", new_callable=AsyncMock) as mock_extract:
        mock_extract.return_value = mock_result
        result = await run_pipeline(text, temp_hcc_csv)
        
        assert result["processed_text"] == "Assessment\n1. Diabetes (E119)"
        assert len(result["hcc_matches"]) == 1
        assert result["hcc_matches"][0]["icd_10_code"] == "E11.9"
