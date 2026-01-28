import os
from firebase_functions import firestore_fn
from firebase_admin import initialize_app

# Initialize Firebase Admin (Fast)
initialize_app()

@firestore_fn.on_document_created(
    document="jobs/{jobId}", 
    max_instances=2, 
    concurrency=1,
    secrets=["GOOGLE_API_KEY"]
)
def process_new_medical_job(event: firestore_fn.Event[firestore_fn.DocumentSnapshot | None]) -> None:
    """
    Triggered when a new job document is created in Firestore.
    """
    # Lazy load EVERYTHING heavy inside the handler to prevent deployment timeouts
    import io
    import asyncio
    from firebase_admin import storage
    from core.workflow import run_pipeline
    from infra.job_manager import JobManager
    from infra.logging_config import logger
    from infra.file_io import read_text_file

    snapshot = event.data
    if snapshot is None:
        return
    
    job_data = snapshot.to_dict()
    job_id = event.params["jobId"]
    
    # Only process if it's coming from the serverless flow (has storage_path)
    if "storage_path" not in job_data or job_data.get("status") != "IN QUEUE":
        logger.info(f"Skipping job {job_id}: Not a serverless upload or already processed.")
        return

    logger.info(f"Cloud Function: Processing serverless job {job_id} for file {job_data.get('filename')}")
    
    try:
        # 1. Download file content from Firebase Storage
        bucket = storage.bucket()
        blob = bucket.blob(job_data["storage_path"])
        content_bytes = blob.download_as_bytes()
        
        filename = job_data.get("filename", "unknown.txt")
        
        # We need a file-like object for read_text_file
        content = read_text_file(io.BytesIO(content_bytes), filename=filename)
        
        if not content or content.startswith("Error"):
            raise ValueError(f"Could not read file from storage: {content}")

        # 2. Run the medical coding pipeline using a Managed Loop Bridge
        # This prevents the "Event loop is closed" error caused by gRPC/Gemini
        hcc_csv_path = os.path.join(os.path.dirname(__file__), "codes_template", "HCC_relevant_codes.csv")
        
        try:
            loop = asyncio.get_event_loop()
        except RuntimeError:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
        loop.run_until_complete(run_pipeline(content, hcc_csv_path, job_id=job_id))
        
        logger.info(f"Cloud Function: Successfully completed job {job_id}")
        
    except Exception as e:
        logger.error(f"Cloud Function Error (Job {job_id}): {str(e)}")
        JobManager.update_job_status(job_id, "FAILED")
