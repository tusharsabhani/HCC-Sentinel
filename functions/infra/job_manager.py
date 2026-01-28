from datetime import datetime
from infra.firebase_config import get_firestore_db
from infra.logging_config import logger

class JobManager:
    @staticmethod
    def create_job(filename: str, user_id: str = "anonymous"):
        """Initializes a job record in Firestore and returns the job_id."""
        db = get_firestore_db()
        job_ref = db.collection("jobs").document()
        job_id = job_ref.id
        
        job_data = {
            "id": job_id,
            "filename": filename,
            "user_id": user_id,
            "status": "IN QUEUE",
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "results": None,
            "progress": 0
        }
        
        job_ref.set(job_data)
        logger.info(f"Created Job: {job_id} for file {filename}")
        return job_id

    @staticmethod
    def update_job_status(job_id: str, status: str, progress: int = None, results: dict = None):
        """Updates the status and progress of a job."""
        db = get_firestore_db()
        job_ref = db.collection("jobs").document(job_id)
        
        updates = {
            "status": status,
            "updated_at": datetime.utcnow()
        }
        if progress is not None:
            updates["progress"] = progress
        if results is not None:
            updates["results"] = results
            
        job_ref.update(updates)
        logger.info(f"Updated Job {job_id}: {status} ({progress}%)")

    @staticmethod
    def get_job(job_id: str):
        """Retrieves a job record from Firestore."""
        db = get_firestore_db()
        doc = db.collection("jobs").document(job_id).get()
        return doc.to_dict() if doc.exists else None
