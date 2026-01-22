import pytest
import asyncio
from unittest.mock import AsyncMock, patch
from src.llm_service import extract_conditions_from_text, ExtractionResult, MedicalCondition

@pytest.mark.asyncio
async def test_extract_conditions_from_text():
    # Mock response data
    mock_response = {
        "conditions": [
            {"condition_name": "Diabetes", "icd_10_code": "E11.9"},
            {"condition_name": "Hypertension", "icd_10_code": "I10"}
        ]
    }
    
    with patch("src.llm_service.ChatGoogleGenerativeAI") as mock_llm_cls:
        mock_llm_instance = mock_llm_cls.return_value
        mock_llm_instance.ainvoke = AsyncMock(return_value=mock_response)
        
        with patch("langchain_core.runnables.base.RunnableSequence.ainvoke", new_callable=AsyncMock) as mock_ainvoke:
            mock_ainvoke.return_value = mock_response
            
            result = await extract_conditions_from_text("Sample patient info")
            
            assert isinstance(result, ExtractionResult)
            assert len(result.conditions) == 2
            assert result.conditions[0].condition_name == "Diabetes"
            assert result.conditions[0].icd_10_code == "E11.9"

@pytest.mark.asyncio
async def test_extract_conditions_empty_response():
    with patch("langchain_core.runnables.base.RunnableSequence.ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.return_value = {}
        
        result = await extract_conditions_from_text("Empty note")
        assert len(result.conditions) == 0

@pytest.mark.asyncio
async def test_extract_conditions_error():
    with patch("langchain_core.runnables.base.RunnableSequence.ainvoke", new_callable=AsyncMock) as mock_ainvoke:
        mock_ainvoke.side_effect = Exception("LLM Error")
        
        result = await extract_conditions_from_text("Error note")
        assert len(result.conditions) == 0
