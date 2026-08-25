import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from firebase_db import db

def run():
    print("Updating settings in DB...")
    settings_doc = db.collection('settings').document('global').get()
    if settings_doc.exists:
        data = settings_doc.to_dict()
        if data.get('contact_email') != 'msfurnitureglry@gmail.com':
            db.collection('settings').document('global').update({'contact_email': 'msfurnitureglry@gmail.com'})
            print("Settings updated to msfurnitureglry@gmail.com")
        else:
            print("Settings already have the correct email.")
    else:
        print("Settings global document does not exist!")

if __name__ == "__main__":
    run()
