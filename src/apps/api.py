import os
import io
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from core.workflow import run_pipeline
from infra.file_io import read_text_file
from infra.logging_config import logger

app = FastAPI(title="AI Medical Coder API")

# Default HCC Path
HCC_CSV_PATH = os.path.join("codes_template", "HCC_relevant_codes.csv")

@app.get("/")
async def health_check():
    """Health check endpoint to verify the API is running."""
    return {"status": "healthy", "service": "AI Medical Coder"}

@app.post("/process")
async def process_clinical_note(file: UploadFile = File(...)):
    """
    Accepts a clinical note file (PDF, DOCX, or TXT) and processes it
    to extract medical conditions and validate HCC relevance.
    """
    try:
        # Read the file content using our unified reader
        # UploadFile.file is a file-like object
        content = read_text_file(file.file, filename=file.filename)
        
        if not content or content.startswith("Error"):
            raise HTTPException(status_code=400, detail=f"Could not read file: {content}")

        # Run the pipeline
        result = await run_pipeline(content, HCC_CSV_PATH)
        
        return result
    except Exception as e:
        logger.error(f"API Processing Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal Server Error: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app)
