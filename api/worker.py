import os
import sys
import io
from datetime import datetime

# Add src to path
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from fastapi import FastAPI, Request
import httpx

from core.workflow import run_pipeline
from infra.file_io import read_text_file
from infra.firebase_config import get_firestore_db
from infra.logging_config import logger

app = FastAPI()

# Default HCC Path relative to project root
HCC_CSV_PATH = os.path.join("codes_template", "HCC_relevant_codes.csv")

@app.post("/api/worker")
async def worker_handler(request: Request):
    """
    Background worker triggered by QStash.
    1. Extracts text from the uploaded blob.
    2. Runs the AI condition extraction workflow.
    3. Updates Firestore at each stage.
    """
    db = get_firestore_db()
    
    try:
        # 1. Parse incoming QStash body
        body = await request.json()
        job_id = body.get("jobId")
        
        if not job_id:
            logger.error("Worker received request without jobId")
            return {"status": "error", "message": "Missing jobId"}

        # Fetch job details from Firestore
        job_ref = db.collection("jobs").document(job_id)
        job_doc = job_ref.get()
        
        if not job_doc.exists:
            logger.error(f"Job {job_id} not found in Firestore")
            return {"status": "error", "message": "Job not found"}
            
        data = job_doc.to_dict()
        blob_url = data.get("blobUrl")
        file_name = data.get("fileName")

        # 2. Extract Text (Stage: EXTRACTING)
        job_ref.update({
            "status": "EXTRACTING",
            "updatedAt": datetime.utcnow().isoformat()
        })
        
        async with httpx.AsyncClient() as client:
            resp = await client.get(blob_url)
            if resp.status_code != 200:
                raise Exception(f"Failed to download blob: {resp.status_code}")
            
            # Use our unified reader on the downloaded bytes
            file_bytes = resp.content
            # Wrap bytes in a file-like object for read_text_file
            content = read_text_file(io.BytesIO(file_bytes), filename=file_name)

        # 3. AI Analysis (Stage: ANALYZING)
        job_ref.update({
            "status": "ANALYZING",
            "updatedAt": datetime.utcnow().isoformat()
        })
        
        # Run the LangGraph pipeline
        result = await run_pipeline(content, HCC_CSV_PATH)

        # 4. Save Results (Stage: COMPLETED)
        job_ref.update({
            "status": "COMPLETED",
            "results": {
                "hcc_matches": result.get("hcc_matches", []),
                "regex_matches": result.get("regex_matches", []),
                "extracted_conditions": result.get("extracted_conditions", [])
            },
            "updatedAt": datetime.utcnow().isoformat()
        })
        
        return {"status": "success", "jobId": job_id}

    except Exception as e:
        logger.error(f"Worker Error for job {job_id if 'job_id' in locals() else 'unknown'}: {str(e)}")
        # Update job with error status if possible
        if 'job_ref' in locals():
            job_ref.update({
                "status": "ERROR",
                "error": str(e),
                "updatedAt": datetime.utcnow().isoformat()
            })
        return {"status": "error", "message": str(e)}

# Entry point for Vercel
# Vercel will look for 'app' in the file
