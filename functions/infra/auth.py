from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import firebase_admin
from firebase_admin import auth
from infra.firebase_config import get_firestore_db
from infra.logging_config import logger

# Initialize security scheme
security = HTTPBearer()

async def get_current_user(res: HTTPAuthorizationCredentials = Depends(security)):
    """
    Dependency that verifies the Firebase ID Token in the Authorization header.
    Returns the user data if valid, raises 401 otherwise.
    """
    # Ensure Firebase is initialized
    get_firestore_db()
    
    token = res.credentials
    try:
        # Verify the token against Firebase
        decoded_token = auth.verify_id_token(token)
        return decoded_token
    except Exception as e:
        logger.error(f"Auth Error: {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired authentication token",
            headers={"WWW-Authenticate": "Bearer"},
        )

def verify_reviewer_role(user: dict = Depends(get_current_user)):
    """
    Optional: Specific check for the 'tushar_reviewer' user/role.
    """
    # For this challenge, we can just ensure they are logged in.
    # We could also check for a specific email or UID.
    return user
