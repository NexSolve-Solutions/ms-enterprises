import os
import sys
import shutil
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import firebase_db

db = firebase_db.db

# Source paths of generated images
images_mapping = {
    'prod_sofa_cover': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_sofa_cover_1783536364321.png',
    'prod_chair_covers': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_chair_covers_1783536377876.png',
    'prod_cushion_covers': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_cushion_covers_1783536390820.png',
    'prod_lumbar_covers': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_lumbar_covers_1783536403636.png',
    'prod_curtains': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_curtains_1783536416230.png',
    'prod_blankets': 'C:/Users/Charan/.gemini/antigravity/brain/121eb25b-bb1b-498b-b644-f0c141e94aa9/prod_blankets_1783536430619.png'
}

# Copy images to static/uploads/
dest_dir = 'static/uploads/'
os.makedirs(dest_dir, exist_ok=True)

uploaded_images = {}
for name, src_path in images_mapping.items():
    if os.path.exists(src_path):
        dest_filename = f"{name}.png"
        dest_path = os.path.join(dest_dir, dest_filename)
        shutil.copy(src_path, dest_path)
        uploaded_images[name] = f"/static/uploads/{dest_filename}"
        print(f"Copied {src_path} -> {dest_path}")
    else:
        print(f"Warning: source file {src_path} not found!")

# Define products to add
new_products = [
    {
        'id': 'premium_sofa_cover_01',
        'name': 'MS Premium Knitted Sofa Cover',
        'slug': 'ms-premium-knitted-sofa-cover',
        'category_id': 8, # Decor & Lighting
        'category_name': 'Decor & Lighting',
        'description': 'Protect and elevate your sofas with our signature stretchable knitted sofa cover. Crafted from premium high-density fabric for maximum comfort and snag-free snuggling.',
        'short_description': 'Snug stretchable knitted cover for standard sofas.',
        'price': 1999,
        'offer_price': 1299,
        'sku': 'FC-SC-01',
        'images': [uploaded_images.get('prod_sofa_cover', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 1,
        'stock': 50
    },
    {
        'id': 'premium_chair_covers_02',
        'name': 'MS Velvet Stretchable Dining Chair Covers (Set of 6)',
        'slug': 'ms-velvet-stretchable-dining-chair-covers-set-of-6',
        'category_id': 8,
        'category_name': 'Decor & Lighting',
        'description': 'Revitalize your dining setup with our premium velvet dining chair covers. Super stretchable snuggable material with SnugFit design, snaps easily onto standard chairs and is fully machine washable.',
        'short_description': 'Snug SnugFit velvet covers for dining room chairs.',
        'price': 2499,
        'offer_price': 1599,
        'sku': 'FC-CC-02',
        'images': [uploaded_images.get('prod_chair_covers', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 2,
        'stock': 40
    },
    {
        'id': 'premium_cushion_covers_03',
        'name': 'MS Jacquard Decorative Cushion Covers (Set of 5)',
        'slug': 'ms-jacquard-decorative-cushion-covers-set-of-5',
        'category_id': 8,
        'category_name': 'Decor & Lighting',
        'description': 'A luxurious set of 5 jacquard cushion covers with intricate gold metallic patterns. Designed with heavy textured premium weaving and concealed zippers, the perfect accent for luxury living rooms.',
        'short_description': 'Set of 5 jacquard covers with elegant gold patterns.',
        'price': 1499,
        'offer_price': 999,
        'sku': 'FC-CUS-03',
        'images': [uploaded_images.get('prod_cushion_covers', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 3,
        'stock': 60
    },
    {
        'id': 'premium_lumbar_covers_04',
        'name': 'MS Textured Lumbar Support Pillow Covers (Set of 2)',
        'slug': 'ms-textured-lumbar-support-pillow-covers-set-of-2',
        'category_id': 8,
        'category_name': 'Decor & Lighting',
        'description': 'Bring ergonomic elegance to your seating with these textured lumbar cushion covers. Woven with thick cotton thread patterns and heavy zippers, providing maximum lower back support styling.',
        'short_description': 'Set of 2 geometric lumbar support covers.',
        'price': 999,
        'offer_price': 699,
        'sku': 'FC-LUM-04',
        'images': [uploaded_images.get('prod_lumbar_covers', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 4,
        'stock': 75
    },
    {
        'id': 'premium_curtains_05',
        'name': 'MS Elegance Linen Blackout Curtains (Set of 2)',
        'slug': 'ms-elegance-linen-blackout-curtains-set-of-2',
        'category_id': 8,
        'category_name': 'Decor & Lighting',
        'description': 'Luxurious heavy linen curtains that block out direct sunlight while preserving a premium, airy elegance in your living room or bedroom. Comes with solid brass eyelets and heavy bottom hems for beautiful draping.',
        'short_description': 'Heavy linen blackout curtains with brass eyelets.',
        'price': 3999,
        'offer_price': 2499,
        'sku': 'FC-CUR-05',
        'images': [uploaded_images.get('prod_curtains', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 5,
        'stock': 35
    },
    {
        'id': 'premium_blankets_06',
        'name': 'MS Soft Waffle Knitted Throw Blanket',
        'slug': 'ms-soft-waffle-knitted-throw-blanket',
        'category_id': 8,
        'category_name': 'Decor & Lighting',
        'description': 'Indulge in cozy warmth with our signature waffle knitted blanket. Beautifully woven from ultra-soft premium yarn, perfect for draping over beds, sofas, or lounging on chilly evenings.',
        'short_description': 'Cozy ultra-soft waffle knitted throw blanket.',
        'price': 2999,
        'offer_price': 1799,
        'sku': 'FC-BLN-06',
        'images': [uploaded_images.get('prod_blankets', '/static/uploads/prod_generic_1.webp')],
        'is_premium': True,
        'is_featured': True,
        'is_best_seller': True,
        'is_new_arrival': True,
        'status': 'active',
        'display_order': 6,
        'stock': 45
    }
]

# Write to Firestore
for prod in new_products:
    prod_id = prod['id']
    doc_ref = db.collection('products').document(prod_id)
    doc_ref.set(prod)
    print(f"Added product: {prod['name']} to Firestore.")

# Touch catalogue update to reload cache
firebase_db.touch_catalogue_update()
print("Updated database cache successfully!")
