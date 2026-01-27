# AI Medical Coding Project Summary

## Project Overview
This project is an AI-powered medical coding pipeline designed to process clinical progress notes. It automatically extracts medical conditions and their associated ICD-10 codes using **LangGraph** and **Gemini**, then validates these findings against a reference list of HCC (Hierarchical Condition Category) relevant codes.

## Model Choice
The project utilizes **Gemini 2.5 Flash** (via `gemini-flash-latest`). While the initial design called for Gemini 1.5 Flash, it was not available in the free tier during development, so the latest available flash model was implemented to ensure performance and cost-efficiency.

## Folder Structure
- `src/app.py`: Streamlit multi-file dashboard.
- `src/main.py`: CLI entry point for batch processing.
- `src/llm_service.py`: Gemini extraction logic and prompts.
- `src/workflow.py`: LangGraph state machine (Segment → Extract → Validate).
- `src/utils.py`: Text parsing and HCC CSV validation helpers.
- `codes_template/`: Reference library for HCC-relevant ICD-10 codes.
- `test/`: Project test suite (Pytest).

## Execution Modes

### 1. Streamlit UI (Interactive Mode)
- **Multi-File Upload**: Users can upload multiple clinical notes simultaneously.
- **Batch Processing**: To manage resources and rate limits, the UI processes files in batches of 4 using an asynchronous semaphore.
- **Smart Toggle**: By default, each result block shows only **HCC Relevant Matches** (found by both the LLM and the regex scanner). A "Show all extracted data" toggle allows users to see everything the LLM found.
- **Visual Feedback**: Tables are color-coded for quick verification:
    - **Green**: Indicates a confirmed match (present in CSV).
    - **Red**: Indicates the code was not found in the reference CSV.

### 2. Docker (Automated Batch Mode)
- **Folder-Level Processing**: The Docker container scans the specified input directory and processes every file found.
- **Detailed Text Output**: For each processed file, a `.txt` report is generated in the `out/` folder, clearly listing:
    1. A complete list of all conditions extracted by the LLM.
    2. A filtered list of HCC-relevant matches found in the reference CSV.

### 3. LangGraph Dev Mode
- **Workflow Visualization**: Developers can run the project in dev mode to visualize the state machine, inspect the data flow between nodes (Segment → Extract → Validate), and debug the pipeline logic in real-time.

### 4. Test Suite
- **Comprehensive Testing**: The project includes a full suite of unit and integration tests covering the LLM service, utility functions, and the core LangGraph workflow to ensure reliability and accurate extraction.
## Project Structure (Restructured)
The project follow a decoupled architecture:
- `src/infra/`: Infrastructure layer (LLM service, File I/O, Logging).
- `src/core/`: Core orchestration (LangGraph Workflow).
- `src/logic/`: Business logic and medical rules (HCC lookup, Validation, Utils).
- `src/apps/`: Consumer applications (Streamlit UI, CLI tool).
- `test/`: Comprehensive test suite.
- `codes_template/`: Reference HCC data.
- `input/`: Default directory for clinical notes.
