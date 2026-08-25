import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db

products_ref = db.collection('products')
docs = products_ref.stream()

count = 0
for doc in docs:
    p = doc.to_dict()
    updates = {}
    if 'wishlist_count' not in p:
        updates['wishlist_count'] = 0
    if 'cart_count' not in p:
        updates['cart_count'] = 0
        
    if updates:
        products_ref.document(doc.id).update(updates)
        count += 1
        print(f"Updated product {doc.id} ({p.get('name')}) with defaults: {updates}")

print(f"Migration completed. Updated {count} products.")
firebase_db.touch_catalogue_update()
print("Invalidated database cache.")
