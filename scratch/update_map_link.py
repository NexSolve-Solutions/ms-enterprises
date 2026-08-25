import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_db import db, touch_catalogue_update

def update():
    settings_ref = db.collection('settings').document('global')
    settings_doc = settings_ref.get()
    if settings_doc.exists:
        data = settings_doc.to_dict()
        old_map = data.get('google_map_link', '')
        # Replace TSR Kalyanamandapam with MS Enterprises in the label
        new_map = old_map.replace('TSR%20Kalyanamandapam', 'MS%20Enterprises')
        
        settings_ref.update({
            'google_map_link': new_map
        })
        print(f"Map updated from:\n{old_map}\n\nto:\n{new_map}")
        touch_catalogue_update()
        print("Success! Firestore updated and cache cleared.")
    else:
        print("Settings doc does not exist!")

if __name__ == '__main__':
    update()
