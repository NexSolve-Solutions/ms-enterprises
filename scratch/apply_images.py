import sys
import os
import shutil

sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")
from firebase_db import db

# The brain directory path where images were saved
BRAIN_DIR = r"C:\Users\gurup\.gemini\antigravity\brain\2db70d8f-b8ce-4fdf-adbb-3692af666b1c"
STATIC_PRODUCTS_DIR = r"c:\Users\gurup\Downloads\MS enterprises--\MS enterprises\static\uploads\products"
STATIC_CATEGORIES_DIR = r"c:\Users\gurup\Downloads\MS enterprises--\MS enterprises\static\uploads\categories"

cat_map = {
    1: 'sofas',
    2: 'beds',
    3: 'dining_sets',
    4: 'office_furniture',
    5: 'wardrobes',
    6: 'tables',
    7: 'chairs',
    8: 'decor_lighting',
    9: 'storage_cabinets',
    10: 'mattresses',
    11: 'chairs',
    12: 'office_furniture',
}

def find_image(prefix):
    for f in os.listdir(BRAIN_DIR):
        if f.startswith(prefix) and f.endswith('.jpg'):
            return os.path.join(BRAIN_DIR, f)
    return None

def run():
    print("Applying images to products and categories...")
    
    # Copy images and prepare paths
    img_paths = {}
    for cat_id, prefix in cat_map.items():
        src = find_image(prefix)
        if src:
            dst_name = f"{prefix}_generated.webp"
            dst = os.path.join(STATIC_PRODUCTS_DIR, dst_name)
            shutil.copy2(src, dst)
            
            dst_cat = os.path.join(STATIC_CATEGORIES_DIR, dst_name)
            shutil.copy2(src, dst_cat)
            
            img_paths[cat_id] = f"/static/uploads/products/{dst_name}"
            print(f"Copied {prefix} to {dst}")
        else:
            print(f"Warning: Image for {prefix} not found.")

    # Update Categories
    cats = db.collection('categories').get()
    for c in cats:
        d = c.to_dict()
        c_id = d.get('id')
        if not d.get('image_url') or 'generic' in d.get('image_url'):
            if c_id in img_paths:
                c.reference.update({'image_url': f"/static/uploads/categories/{cat_map[c_id]}_generated.webp"})
                print(f"Updated category {d.get('name')} image.")

    # Update Products
    prods = db.collection('products').get()
    for p in prods:
        d = p.to_dict()
        images = d.get('images', [])
        if not images or len(images) == 0 or 'generic' in images[0]:
            cat_id = d.get('category_id')
            if cat_id in img_paths:
                p.reference.update({'images': [img_paths[cat_id]]})
                print(f"Updated product {d.get('name')} image.")
                
    # Update Offer Banners and Hero Banners missing images
    for coll in ['hero_banners', 'offer_banners', 'category_hero_banners', 'category_offer_banners']:
        docs = db.collection(coll).get()
        for doc in docs:
            d = doc.to_dict()
            if not d.get('image_url') or 'generic' in d.get('image_url'):
                # just assign a nice image like sofas
                if 1 in img_paths:
                    doc.reference.update({'image_url': img_paths[1]})
                    print(f"Updated {coll} {d.get('title')} image.")

    print("Finished applying images.")

if __name__ == "__main__":
    run()
