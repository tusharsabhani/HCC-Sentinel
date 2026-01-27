import os
import firebase_admin
from firebase_admin import credentials, firestore
import json

def get_firestore_db():
    """Initializes and returns a Firestore client."""
    if not firebase_admin._apps:
        # Check for service account JSON in env var (for Vercel/Production)
        sa_json = os.getenv("FIREBASE_SERVICE_ACCOUNT")
        if sa_json:
            try:
                # sa_json might be a stringified JSON
                sa_info = json.loads(sa_json)
                cred = credentials.Certificate(sa_info)
                firebase_admin.initialize_app(cred)
            except Exception as e:
                print(f"Error initializing Firebase with service account: {e}")
                # Fallback to default (might work in some environments)
                firebase_admin.initialize_app()
        else:
            # Local development fallback
            firebase_admin.initialize_app()
    
    return firestore.client()
