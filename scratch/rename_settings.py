import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db
settings_ref = db.collection('settings').document('global')
doc = settings_ref.get()
if doc.exists:
    data = doc.to_dict()
    updated_data = {}
    for key, val in data.items():
        if isinstance(val, str):
            new_val = val.replace("MS Enterprises", "MS Furniture Gallery")
            new_val = new_val.replace("MS ENTERPRISES", "MS FURNITURE GALLERY")
            new_val = new_val.replace("ms enterprises", "ms furniture gallery")
            if new_val != val:
                updated_data[key] = new_val
                print(f"Updating field '{key}': '{val}' -> '{new_val}'")
    if updated_data:
        settings_ref.update(updated_data)
        print("Updated Firestore settings document successfully!")
        firebase_db.touch_catalogue_update()
        print("Invalidated cache successfully.")
    else:
        print("No brand name occurrences found in site settings document.")
