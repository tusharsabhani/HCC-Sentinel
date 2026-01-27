import os
import uuid
import sys
from datetime import datetime
from typing import List

# Add src to path so we can import infra/logic
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "src"))

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from vercel_blob import put
import httpx

from infra.firebase_config import get_firestore_db
from infra.logging_config import logger

app = FastAPI()

# Enable CORS for the frontend (Firebase Hosting)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, replace with your Firebase Hosting URL
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/api/process")
async def process_files(files: List[UploadFile] = File(...)):
    """
    Handles batch upload: 
    1. Uploads files to Vercel Blob.
    2. Creates Firestore job records.
    3. Triggers Upstash QStash for background processing.
    """
    db = get_firestore_db()
    job_ids = []
    
    QSTASH_TOKEN = os.getenv("QSTASH_TOKEN")
    # This should be the URL of our worker endpoint on Vercel
    # Vercel provides a VERCEL_URL env var
    VERCEL_URL = os.getenv("VERCEL_URL", "hcc-sentinel.vercel.app")
    WORKER_URL = f"https://{VERCEL_URL}/api/worker"

    if not QSTASH_TOKEN:
        logger.error("QSTASH_TOKEN not found in environment variables")
        raise HTTPException(status_code=500, detail="Server configuration error")

    for file in files:
        try:
            # 1. Upload to Vercel Blob
            file_content = await file.read()
            # vercel_blob.put returns the url
            blob_url = put(file.filename, file_content)
            
            # 2. Create Job ID and Firestore Entry
            job_id = str(uuid.uuid4())
            job_data = {
                "jobId": job_id,
                "fileName": file.filename,
                "blobUrl": blob_url,
                "status": "UPLOADED",
                "results": None,
                "createdAt": datetime.utcnow().isoformat(),
                "updatedAt": datetime.utcnow().isoformat()
            }
            
            db.collection("jobs").document(job_id).set(job_data)
            
            # 3. Trigger QStash
            # QStash requires it to be a POST request to the worker URL
            async with httpx.AsyncClient() as client:
                qstash_resp = await client.post(
                    f"https://qstash.upstash.io/v1/publish/{WORKER_URL}",
                    headers={
                        "Authorization": f"Bearer {QSTASH_TOKEN}",
                        "Content-Type": "application/json"
                    },
                    json={"jobId": job_id}
                )
                
                if qstash_resp.status_code != 201:
                    logger.error(f"QStash trigger failed for {job_id}: {qstash_resp.text}")
                    # We continue even if one fails, but log it
            
            job_ids.append(job_id)
            
        except Exception as e:
            logger.error(f"Error processing file {file.filename}: {str(e)}")
            continue

    return {"status": "success", "jobs": job_ids}

# Entry point for Vercel
# Vercel will look for 'app' in the file
