import os
import logging
from google.cloud import firestore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Firestore client. Assumes GOOGLE_APPLICATION_CREDENTIALS or gcloud auth is set up.
# For local testing without creds, this might fail, so we wrap it in a try-except.
try:
    db = firestore.Client()
    FIRESTORE_AVAILABLE = True
except Exception as e:
    logger.warning(f"Could not initialize Firestore client: {e}. Will fall back to in-memory mode if needed.")
    FIRESTORE_AVAILABLE = False

def save_generation_data(match_url: str, commentary: str, drama: str, scout_summary: str, conspiracy: str, final_script: str):
    """
    Saves the entire generation pipeline data to Firestore for analytics and record-keeping.
    """
    if not FIRESTORE_AVAILABLE:
        logger.info("Firestore not available. Skipping DB save.")
        return None
        
    try:
        doc_ref = db.collection('scriptwriter_leaks').document()
        doc_ref.set({
            'match_url': match_url,
            'commentary': commentary,
            'drama': drama,
            'scout_summary': scout_summary,
            'conspiracy': conspiracy,
            'final_script': final_script,
            'timestamp': firestore.SERVER_TIMESTAMP
        })
        logger.info(f"Successfully saved run to Firestore with ID: {doc_ref.id}")
        return doc_ref.id
    except Exception as e:
        logger.error(f"Failed to save to Firestore: {e}")
        return None
