import os
import ssl
import certifi

def configure_grpc_ssl():
    # Merge certifi CA bundle with Windows Trust Store root certificates
    pem_certs = ""
    try:
        with open(certifi.where(), "r", encoding="utf-8") as f:
            pem_certs = f.read()
    except Exception as e:
        print(f"Warning reading certifi CA bundle: {e}")
        
    try:
        win_count = 0
        for store_name in ["ROOT", "CA", "MY"]:
            for cert, encoding, trust in ssl.enum_certificates(store_name):
                if encoding == "x509_asn":
                    try:
                        pem_certs += "\n" + ssl.DER_cert_to_PEM_cert(cert)
                        win_count += 1
                    except Exception:
                        pass
        print(f"Appended {win_count} Windows certificate store roots.")
    except Exception as e:
        print(f"Error enumerating Windows certs: {e}")
        
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cert_path = os.path.join(project_dir, "wincerts.pem").replace("\\", "/")
    with open(cert_path, "w", encoding="utf-8") as f:
        f.write(pem_certs)
        
    os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = cert_path
    print(f"GRPC_DEFAULT_SSL_ROOTS_FILE_PATH set to {cert_path}")

configure_grpc_ssl()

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
    if doc.exists:
        print(f"Global Whatsapp Number: {doc.to_dict().get('whatsapp_number')}")
except Exception as e:
    print(f"Connection Failed: {e}")
