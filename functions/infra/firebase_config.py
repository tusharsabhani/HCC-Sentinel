import os
import firebase_admin
from firebase_admin import credentials, firestore
import json

def get_firestore_db():
    """Initializes and returns a Firestore client."""
    if not firebase_admin._apps:
        # 1. Check for service account JSON file (Local priority)
        sa_path = os.path.join(os.getcwd(), "firebase-service-account.json")
        
        # 2. Check for service account JSON in env var (for Vercel/Production)
        sa_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        
        try:
            if os.path.exists(sa_path):
                cred = credentials.Certificate(sa_path)
                firebase_admin.initialize_app(cred)
            elif sa_json:
                sa_info = json.loads(sa_json)
                cred = credentials.Certificate(sa_info)
                firebase_admin.initialize_app(cred)
            else:
                # Default credentials (e.g. if running in GCP environment)
                firebase_admin.initialize_app()
        except Exception as e:
            print(f"Error initializing Firebase: {e}")
            # Final fallback
            if not firebase_admin._apps:
                firebase_admin.initialize_app()
    
    return firestore.client()
