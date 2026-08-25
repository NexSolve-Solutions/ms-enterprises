import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db

# Define new categories
new_categories = [
    {
        'id': 13,
        'name': 'Sofa Cover',
        'slug': 'sofa-covers',
        'image_url': '/static/uploads/prod_sofa_cover.png',
        'status': 'active',
        'display_order': 13
    },
    {
        'id': 14,
        'name': 'Chair Covers',
        'slug': 'chair-covers',
        'image_url': '/static/uploads/prod_chair_covers.png',
        'status': 'active',
        'display_order': 14
    },
    {
        'id': 15,
        'name': 'Cushion Covers',
        'slug': 'cushion-covers',
        'image_url': '/static/uploads/prod_cushion_covers.png',
        'status': 'active',
        'display_order': 15
    },
    {
        'id': 16,
        'name': 'Lumbar Covers',
        'slug': 'lumbar-covers',
        'image_url': '/static/uploads/prod_lumbar_covers.png',
        'status': 'active',
        'display_order': 16
    },
    {
        'id': 17,
        'name': 'Curtains',
        'slug': 'curtains',
        'image_url': '/static/uploads/prod_curtains.png',
        'status': 'active',
        'display_order': 17
    },
    {
        'id': 18,
        'name': 'Blankets',
        'slug': 'blankets',
        'image_url': '/static/uploads/prod_blankets.png',
        'status': 'active',
        'display_order': 18
    }
]

# Write categories to Firestore
for cat in new_categories:
    cat_id = str(cat['id'])
    db.collection('categories').document(cat_id).set(cat)
    print(f"Added category: {cat['name']} to Firestore.")

# Map products to their new standalone categories
product_updates = {
    'premium_sofa_cover_01': {'category_id': 13, 'category_name': 'Sofa Cover'},
    'premium_chair_covers_02': {'category_id': 14, 'category_name': 'Chair Covers'},
    'premium_cushion_covers_03': {'category_id': 15, 'category_name': 'Cushion Covers'},
    'premium_lumbar_covers_04': {'category_id': 16, 'category_name': 'Lumbar Covers'},
    'premium_curtains_05': {'category_id': 17, 'category_name': 'Curtains'},
    'premium_blankets_06': {'category_id': 18, 'category_name': 'Blankets'}
}

# Update products in Firestore
for prod_id, updates in product_updates.items():
    db.collection('products').document(prod_id).update(updates)
    print(f"Updated product {prod_id} with new category info.")

# Touch catalogue update to reload cache
firebase_db.touch_catalogue_update()
print("Updated database cache successfully!")
