import sys
import os
# To run both streamlit & langgraph dev
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from typing import TypedDict, List, Annotated
from langgraph.graph import StateGraph, END
import operator
import asyncio
from infra.llm_service import extract_conditions_from_text
from infra.file_io import load_hcc_codes
from logic.validation import validate_hcc_relevance
from logic.utils import extract_assessment_plan
from infra.logging_config import logger

# Define the state of the graph
class AgentState(TypedDict):
    raw_text: str
    processed_text: str
    extracted_conditions: List[dict]
    hcc_matches: List[dict]
    regex_matches: List[dict]
    hcc_reference_path: str

async def segment_node(state: AgentState):
    """Isolates the relevant section of the clinical note."""
    text = state["raw_text"]
    state["processed_text"] = extract_assessment_plan(text)
    return state

async def extraction_node(state: AgentState):
    """Calls LLM to extract conditions with a 60s retry fallback if empty."""
    text = state["processed_text"]
    result = await extract_conditions_from_text(text)
    
    # Fallback logic: if empty, sleep 60s and retry once
    if not result.conditions:
        logger.warning("No conditions extracted. Retrying in 60 seconds...")
        await asyncio.sleep(60)
        result = await extract_conditions_from_text(text)
        
    state["extracted_conditions"] = [c.model_dump() for c in result.conditions]
    return state

async def validation_node(state: AgentState):
    """Validates conditions against HCC CSV and scans text for codes."""
    hcc_df = load_hcc_codes(state["hcc_reference_path"])
    # LLM Matches
    state["hcc_matches"] = validate_hcc_relevance(state["extracted_conditions"], hcc_df)
    # Regex Matches
    from logic.hcc_lookup import find_hcc_codes_in_text
    state["regex_matches"] = find_hcc_codes_in_text(state["processed_text"], hcc_df)
    return state

# Define the graph
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("segment", segment_node)
workflow.add_node("extract", extraction_node)
workflow.add_node("validate", validation_node)

# Set entry point
workflow.set_entry_point("segment")

# Add edges
workflow.add_edge("segment", "extract")
workflow.add_edge("extract", "validate")
workflow.add_edge("validate", END)

# Compile the graph
app = workflow.compile()

async def run_pipeline(text: str, hcc_csv_path: str):
    """Helper to run the workflow for a single file."""
    initial_state = {
        "raw_text": text,
        "processed_text": "",
        "extracted_conditions": [],
        "hcc_matches": [],
        "regex_matches": [],
        "hcc_reference_path": hcc_csv_path
    }
    return await app.ainvoke(initial_state)
