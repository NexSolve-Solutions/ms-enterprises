import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from firebase_db import db, get_cache

def audit():
    print("Categories:")
    cats = get_cache('categories')
    for c in cats:
        print(f"ID: {c.get('id')}, Slug: {c.get('slug')}, Image: {c.get('image_url')}")
    
    print("\nProducts without images:")
    prods = get_cache('products')
    missing_prods = 0
    for p in prods:
        images = p.get('images', [])
        if not images or len(images) == 0 or images[0].startswith('/static/uploads/products/prod_generic'):
            missing_prods += 1
    print(f"Total products: {len(prods)}, Missing/Generic images: {missing_prods}")

if __name__ == "__main__":
    audit()
