import os
import certifi

# Set CA bundle path with forward slashes for gRPC compatibility on Windows
os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = certifi.where().replace('\\', '/')

import firebase_admin
from firebase_admin import credentials, firestore

print("Initializing Firebase Admin SDK in Python...")
try:
    CRED_PATH = "firebase-credentials.json"
    cred = credentials.Certificate(CRED_PATH)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    # Try reading the settings document
    doc = db.collection('settings').document('global').get()
    print(f"Connection Success! Settings doc exists: {doc.exists}")
except Exception as e:
    print(f"Connection Failed: {e}")
