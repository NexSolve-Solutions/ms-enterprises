import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db
settings_ref = db.collection('settings').document('global')
doc = settings_ref.get()
if doc.exists:
    data = doc.to_dict()
    updated = {}
    
    # 1. Update phone numbers
    updated['contact_phone'] = "+91 96766 67998, +91 90326 11016"
    
    # 2. Update address
    updated['contact_address'] = "MS Furniture Gallery, Main Rd, beside TSR function hall, Mannuru, Rajampet, Andhra Pradesh 516126, India"
    
    # 3. Update established year in story
    story = data.get('about_story', '')
    if "since 2012" in story:
        updated['about_story'] = story.replace("since 2012", "since 2016")
    elif "2012" in story:
        updated['about_story'] = story.replace("2012", "2016")
        
    settings_ref.update(updated)
    print("Updated settings in Firestore successfully!")
    firebase_db.touch_catalogue_update()
    print("Invalidated cache successfully.")
