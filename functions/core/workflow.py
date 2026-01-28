# No sys.path hacks needed in root structure

from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph, END
import asyncio
from infra.llm_service import extract_conditions_from_text
from infra.file_io import load_hcc_codes
from logic.validation import validate_hcc_relevance
from logic.utils import extract_assessment_plan
from infra.logging_config import logger
from infra.job_manager import JobManager

# Define the state of the graph
class AgentState(TypedDict):
    job_id: Optional[str]
    raw_text: str
    processed_text: str
    extracted_conditions: List[dict]
    hcc_matches: List[dict]
    regex_matches: List[dict]
    hcc_reference_path: str

async def segment_node(state: AgentState):
    """Isolates the relevant section of the clinical note."""
    if state.get("job_id"):
        JobManager.update_job_status(state["job_id"], "READING DATA", progress=20)
        
    text = state["raw_text"]
    state["processed_text"] = extract_assessment_plan(text)
    return state

async def extraction_node(state: AgentState):
    """Calls LLM to extract conditions."""
    if state.get("job_id"):
        JobManager.update_job_status(state["job_id"], "EXTRACTING", progress=40)

    text = state["processed_text"]
    result = await extract_conditions_from_text(text)
    
    # Fallback retry
    if not result.conditions:
        logger.warning("No conditions extracted. Retrying in 60 seconds...")
        await asyncio.sleep(60)
        result = await extract_conditions_from_text(text)
        
    state["extracted_conditions"] = [c.model_dump() for c in result.conditions]
    return state

async def validation_node(state: AgentState):
    """Validates conditions against HCC list."""
    if state.get("job_id"):
        JobManager.update_job_status(state["job_id"], "VALIDATING", progress=70)

    hcc_list = load_hcc_codes(state["hcc_reference_path"])
    # LLM Matches
    state["hcc_matches"] = validate_hcc_relevance(state["extracted_conditions"], hcc_list)
    # Regex Matches
    from logic.hcc_lookup import find_hcc_codes_in_text
    state["regex_matches"] = find_hcc_codes_in_text(state["processed_text"], hcc_list)
    
    # Final Update if job_id exists
    if state.get("job_id"):
        results = {
            "hcc_matches": state["hcc_matches"],
            "regex_matches": state["regex_matches"],
            "extracted_conditions": state["extracted_conditions"]
        }
        JobManager.update_job_status(state["job_id"], "COMPLETED", progress=100, results=results)
        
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

async def run_pipeline(text: str, hcc_csv_path: str, job_id: str = None):
    """Helper to run the workflow for a single file."""
    initial_state = {
        "job_id": job_id,
        "raw_text": text,
        "processed_text": "",
        "extracted_conditions": [],
        "hcc_matches": [],
        "regex_matches": [],
        "hcc_reference_path": hcc_csv_path
    }
    return await app.ainvoke(initial_state)
