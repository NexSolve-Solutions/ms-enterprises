import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db

# Set categories 12 and 9 to inactive
db.collection('categories').document('12').update({'status': 'inactive'})
db.collection('categories').document('9').update({'status': 'inactive'})

print("Set Home Office and Storage Cabinets to inactive status.")

# Invalidate cache
firebase_db.touch_catalogue_update()
print("Invalidated cache successfully.")
