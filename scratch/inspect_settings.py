import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json
import firebase_db

db = firebase_db.db
settings_ref = db.collection('settings').document('global')
doc = settings_ref.get()
if doc.exists:
    print("CURRENT_SETTINGS_JSON_START")
    print(json.dumps(doc.to_dict(), indent=2))
    print("CURRENT_SETTINGS_JSON_END")
else:
    print("Site settings document not found!")
