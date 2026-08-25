import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from firebase_db import db

def run():
    new_cats = [
        {"name": "Lumbar Covers", "slug": "lumbar-covers", "description": "Premium decorative lumbar cushions.", "image_url": "/static/uploads/categories/lumbar_covers.webp", "display_order": 13, "status": "active"},
        {"name": "Pillow Covers", "slug": "pillow-covers", "description": "Premium decorative pillow covers.", "image_url": "/static/uploads/categories/pillow_covers.webp", "display_order": 14, "status": "active"},
        {"name": "Sofa Covers", "slug": "sofa-covers", "description": "Fitted, premium sofa covers.", "image_url": "/static/uploads/categories/sofa_covers.webp", "display_order": 15, "status": "active"}
    ]
    
    # Let's get existing categories to find the max ID
    cats = db.collection('categories').get()
    max_id = 0
    existing_slugs = []
    for c in cats:
        d = c.to_dict()
        existing_slugs.append(d.get('slug'))
        try:
            c_id = int(d.get('id', 0))
            if c_id > max_id:
                max_id = c_id
        except:
            pass

    print(f"Max Category ID: {max_id}")
    
    for cat in new_cats:
        if cat['slug'] not in existing_slugs:
            max_id += 1
            cat['id'] = max_id
            print(f"Adding category {cat['name']} with ID {max_id}")
            db.collection('categories').document(str(max_id)).set(cat)
        else:
            print(f"Category {cat['slug']} already exists. Updating image_url...")
            # update image_url just in case
            docs = db.collection('categories').where('slug', '==', cat['slug']).get()
            for doc in docs:
                doc.reference.update({'image_url': cat['image_url']})
                
    print("Categories added/updated successfully.")

if __name__ == "__main__":
    run()
