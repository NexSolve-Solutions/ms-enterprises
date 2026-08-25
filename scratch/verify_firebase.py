import os

# Point gRPC to the custom system + certifi PEM bundle
project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
cert_path = os.path.join(project_dir, "wincerts.pem").replace("\\", "/")
os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = cert_path

import firebase_admin
from firebase_admin import credentials, firestore

print("=====================================================")
print("MS Enterprises Firebase Firestore Verification Utility")
print("=====================================================")

try:
    CRED_PATH = "firebase-credentials.json"
    cred = credentials.Certificate(CRED_PATH)
    firebase_admin.initialize_app(cred)
    db = firestore.client()
    
    print("[+] Firebase Admin SDK initialized successfully.")
    
    # 1. Check settings
    settings_doc = db.collection('settings').document('global').get()
    if settings_doc.exists:
        s = settings_doc.to_dict()
        print(f"[+] Settings doc found. Shop phone: {s.get('contact_phone')}")
    else:
        print("[-] Settings doc missing!")
        
    # 2. Check categories count
    cats = list(db.collection('categories').stream())
    print(f"[+] Total categories in Firestore: {len(cats)}")
    
    # 3. Check products count
    prods = list(db.collection('products').stream())
    print(f"[+] Total products in Firestore: {len(prods)}")
    
    # 4. Check updates log
    update_doc = db.collection('catalogue_updates').document('global').get()
    if update_doc.exists:
        print(f"[+] Updates log found. Last updated: {update_doc.to_dict().get('last_updated')}")
    else:
        print("[-] Updates log missing!")
        
    if len(prods) > 0 and len(cats) > 0 and settings_doc.exists:
        print("\n[+] Verification PASSED! Firestore is fully seeded and operational.")
    else:
        print("\n[-] Verification FAILED! Please inspect data seeding.")
except Exception as e:
    print(f"\n[-] Verification FAILED with error: {e}")
