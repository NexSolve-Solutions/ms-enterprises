import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from firebase_db import db

def run():
    print("Checking Categories...")
    cats = db.collection('categories').get()
    for c in cats:
        d = c.to_dict()
        if not d.get('image_url') or 'generic' in d.get('image_url') or d.get('image_url') == '':
            print(f"Category: {d.get('name')} missing image.")
            
    print("Checking Products...")
    prods = db.collection('products').get()
    missing_count = 0
    categories_to_generate = {}
    for p in prods:
        d = p.to_dict()
        images = d.get('images', [])
        if not images or len(images) == 0 or 'prod_generic' in images[0]:
            cat_id = d.get('category_id')
            if cat_id not in categories_to_generate:
                categories_to_generate[cat_id] = 0
            categories_to_generate[cat_id] += 1
            missing_count += 1
            
    print(f"Total Products missing images: {missing_count}")
    print(f"By Category ID: {categories_to_generate}")

if __name__ == "__main__":
    run()
