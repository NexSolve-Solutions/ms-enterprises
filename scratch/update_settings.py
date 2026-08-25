import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db
settings_ref = db.collection('settings').document('global')

new_settings = {
    'contact_email': 'msfurnitureglry@gmail.com',
    'instagram_url': 'https://www.instagram.com/msenterprises.rjp?igsh=YTZkYndsa3g2M2Mw',
    'youtube_url': 'https://youtube.com/@msfurnituregallery?si=J8Hr65D-y4w7G2Uc',
    'show_instagram': True,
    'show_youtube': True
}

settings_ref.update(new_settings)
print("Updated site settings in Firestore successfully!")

# Touch catalogue update to reload cache
firebase_db.touch_catalogue_update()
print("Invalidated cache successfully.")
