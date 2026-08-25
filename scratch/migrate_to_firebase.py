import os
import sqlite3
import json
from datetime import datetime
import ssl
import certifi

def configure_grpc_ssl():
    # Merge certifi CA bundle with Windows Trust Store root certificates
    pem_certs = ""
    try:
        with open(certifi.where(), "r", encoding="utf-8") as f:
            pem_certs = f.read()
    except Exception as e:
        print(f"Warning reading certifi CA bundle: {e}")
        
    try:
        win_count = 0
        for store_name in ["ROOT", "CA", "MY"]:
            for cert, encoding, trust in ssl.enum_certificates(store_name):
                if encoding == "x509_asn":
                    try:
                        pem_certs += "\n" + ssl.DER_cert_to_PEM_cert(cert)
                        win_count += 1
                    except Exception:
                        pass
        print(f"Appended {win_count} Windows certificate store roots.")
    except Exception as e:
        print(f"Error enumerating Windows certs: {e}")
        
    project_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    cert_path = os.path.join(project_dir, "wincerts.pem").replace("\\", "/")
    with open(cert_path, "w", encoding="utf-8") as f:
        f.write(pem_certs)
        
    os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = cert_path
    print(f"GRPC_DEFAULT_SSL_ROOTS_FILE_PATH set to {cert_path}")

configure_grpc_ssl()

import firebase_admin
from firebase_admin import credentials, firestore

# Initialize Firebase Admin
CRED_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'firebase-credentials.json')
DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'instance', 'catalogue.db')

if not firebase_admin._apps:
    cred = credentials.Certificate(CRED_PATH)
    firebase_admin.initialize_app(cred)

db = firestore.client()

def get_sqlite_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def migrate():
    print("Starting database migration to Firebase Firestore...")
    sqlite_conn = get_sqlite_conn()
    cursor = sqlite_conn.cursor()

    # 1. Migrate settings table
    print("Migrating settings...")
    settings_row = cursor.execute("SELECT * FROM settings WHERE id = 1").fetchone()
    if settings_row:
        settings_dict = dict(settings_row)
        # Delete internal db column id if present
        if 'id' in settings_dict:
            del settings_dict['id']
        db.collection('settings').document('global').set(settings_dict)
        print("Settings migrated successfully.")

    # 2. Migrate categories table
    print("Migrating categories...")
    categories_rows = cursor.execute("SELECT * FROM categories").fetchall()
    for row in categories_rows:
        cat = dict(row)
        cat_id = str(cat['id'])
        # Store clean ID
        db.collection('categories').document(cat_id).set({
            'name': cat['name'],
            'slug': cat['slug'],
            'image_url': cat['image_url'],
            'description': cat['description'],
            'display_order': cat['display_order'],
            'status': cat['status']
        })
    print(f"Migrated {len(categories_rows)} categories.")

    # 3. Migrate subcategories table
    print("Migrating subcategories...")
    subcategories_rows = cursor.execute("SELECT * FROM subcategories").fetchall()
    for row in subcategories_rows:
        sub = dict(row)
        sub_id = str(sub['id'])
        db.collection('subcategories').document(sub_id).set({
            'category_id': str(sub['category_id']),
            'name': sub['name'],
            'slug': sub['slug'],
            'display_order': sub['display_order'],
            'status': sub['status']
        })
    print(f"Migrated {len(subcategories_rows)} subcategories.")

    # 4. Migrate products (denormalizing product images and product variants)
    print("Migrating products...")
    products_rows = cursor.execute("SELECT * FROM products").fetchall()
    
    # Load all images and variants to denormalize in memory
    images_by_product = {}
    images_rows = cursor.execute("SELECT * FROM product_images ORDER BY display_order ASC").fetchall()
    for row in images_rows:
        img = dict(row)
        pid = str(img['product_id'])
        if pid not in images_by_product:
            images_by_product[pid] = []
        images_by_product[pid].append(img['image_url'])

    variants_by_product = {}
    variants_rows = cursor.execute("SELECT * FROM product_variants").fetchall()
    for row in variants_rows:
        v = dict(row)
        pid = str(v['product_id'])
        if pid not in variants_by_product:
            variants_by_product[pid] = []
        variants_by_product[pid].append({
            'name': v['name'],
            'value': v['value'],
            'price_adjustment': v['price_adjustment']
        })

    # Upload products batch by batch
    batch = db.batch()
    count = 0
    
    for row in products_rows:
        p = dict(row)
        p_id = str(p['id'])
        
        # Parse specification JSON
        specs = {}
        if p['specifications']:
            try:
                specs = json.loads(p['specifications'])
            except Exception:
                specs = {}

        # Parse features JSON
        feats = []
        if p['features']:
            try:
                feats = json.loads(p['features'])
            except Exception:
                feats = []

        # Parse created_at
        created_at_dt = datetime.utcnow()
        if p['created_at']:
            try:
                created_at_dt = datetime.strptime(p['created_at'], '%Y-%m-%d %H:%M:%S')
            except Exception:
                pass

        product_doc = {
            'category_id': str(p['category_id']) if p['category_id'] else None,
            'subcategory_id': str(p['subcategory_id']) if p['subcategory_id'] else None,
            'name': p['name'],
            'slug': p['slug'],
            'sku': p['sku'],
            'short_description': p['short_description'],
            'description': p['description'],
            'price': p['price'],
            'offer_price': p['offer_price'],
            'offer_badge': p['offer_badge'],
            'status': p['status'],
            'is_featured': int(p['is_featured']),
            'is_new_arrival': int(p['is_new_arrival']),
            'is_best_seller': int(p['is_best_seller']),
            'is_premium': int(p['is_premium']),
            'specifications': specs,
            'features': feats,
            'created_at': created_at_dt,
            'images': images_by_product.get(p_id, []),
            'variants': variants_by_product.get(p_id, []),
            'display_order': p.get('display_order', 0),
            'wishlist_count': p.get('wishlist_count', 0),
            'cart_count': p.get('cart_count', 0)
        }

        doc_ref = db.collection('products').document(p_id)
        batch.set(doc_ref, product_doc)
        count += 1
        
        # Commit batch every 400 documents (Firestore limit is 500 per batch)
        if count % 400 == 0:
            batch.commit()
            batch = db.batch()
            print(f"Batch committed: {count} products migrated.")
            
    if count % 400 != 0:
        batch.commit()
        print(f"Final batch committed: {count} products migrated.")

    # 5. Migrate hero_banners table
    print("Migrating hero banners...")
    hero_rows = cursor.execute("SELECT * FROM hero_banners").fetchall()
    for row in hero_rows:
        hb = dict(row)
        hb_id = str(hb['id'])
        db.collection('hero_banners').document(hb_id).set({
            'image_url': hb['image_url'],
            'title': hb['title'],
            'subtitle': hb['subtitle'],
            'link_text': hb['link_text'],
            'link_url': hb['link_url'],
            'display_order': hb['display_order'],
            'status': hb['status']
        })
    print(f"Migrated {len(hero_rows)} hero banners.")

    # 6. Migrate offer_banners table
    print("Migrating offer banners...")
    offer_rows = cursor.execute("SELECT * FROM offer_banners").fetchall()
    for row in offer_rows:
        ob = dict(row)
        ob_id = str(ob['id'])
        db.collection('offer_banners').document(ob_id).set({
            'image_url': ob['image_url'],
            'title': ob['title'],
            'subtitle': ob['subtitle'],
            'ending_date': ob['ending_date'],
            'button_text': ob['button_text'],
            'button_link': ob['button_link'],
            'display_order': ob['display_order'],
            'status': ob['status']
        })
    print(f"Migrated {len(offer_rows)} offer banners.")

    # 7. Migrate trust_badges table
    print("Migrating trust badges...")
    tb_rows = cursor.execute("SELECT * FROM trust_badges").fetchall()
    for row in tb_rows:
        tb = dict(row)
        tb_id = str(tb['id'])
        db.collection('trust_badges').document(tb_id).set({
            'icon_svg': tb['icon_svg'],
            'title': tb['title'],
            'description': tb['description'],
            'display_order': tb['display_order']
        })
    print(f"Migrated {len(tb_rows)} trust badges.")

    # 8. Migrate testimonials table
    print("Migrating testimonials...")
    test_rows = cursor.execute("SELECT * FROM testimonials").fetchall()
    for row in test_rows:
        t = dict(row)
        t_id = str(t['id'])
        db.collection('testimonials').document(t_id).set({
            'customer_name': t['customer_name'],
            'customer_photo': t['customer_photo'],
            'city': t['city'],
            'rating': t['rating'],
            'review': t['review'],
            'status': t['status'],
            'display_order': t.get('display_order', 0)
        })
    print(f"Migrated {len(test_rows)} testimonials.")

    # 9. Migrate video_testimonials table
    print("Migrating video testimonials...")
    vt_rows = cursor.execute("SELECT * FROM video_testimonials").fetchall()
    for row in vt_rows:
        vt = dict(row)
        vt_id = str(vt['id'])
        db.collection('video_testimonials').document(vt_id).set({
            'customer_name': vt['customer_name'],
            'video_url': vt['video_url'],
            'thumbnail_url': vt['thumbnail_url'],
            'review_text': vt['review_text'],
            'status': vt['status'],
            'display_order': vt.get('display_order', 0)
        })
    print(f"Migrated {len(vt_rows)} video testimonials.")

    # 10. Migrate category_hero_banners table
    print("Migrating category hero banners...")
    chb_rows = cursor.execute("SELECT * FROM category_hero_banners").fetchall()
    for row in chb_rows:
        chb = dict(row)
        chb_id = str(chb['id'])
        db.collection('category_hero_banners').document(chb_id).set({
            'category_id': str(chb['category_id']),
            'image_url': chb['image_url'],
            'title': chb['title'],
            'button_text': chb['button_text'],
            'offer_text': chb['offer_text'],
            'status': chb['status']
        })
    print(f"Migrated {len(chb_rows)} category hero banners.")

    # 11. Migrate category_offer_banners table
    print("Migrating category offer banners...")
    cob_rows = cursor.execute("SELECT * FROM category_offer_banners").fetchall()
    for row in cob_rows:
        cob = dict(row)
        cob_id = str(cob['id'])
        db.collection('category_offer_banners').document(cob_id).set({
            'category_id': str(cob['category_id']),
            'image_url': cob['image_url'],
            'title': cob['title'],
            'product_image_url': cob['product_image_url'],
            'product_price': cob['product_price'],
            'discount': cob['discount'],
            'status': cob['status']
        })
    print(f"Migrated {len(cob_rows)} category offer banners.")

    # 12. Migrate reviews table
    print("Migrating reviews...")
    rev_rows = cursor.execute("SELECT * FROM reviews").fetchall()
    for row in rev_rows:
        rev = dict(row)
        rev_id = str(rev['id'])
        
        # Parse created_at
        created_at_dt = datetime.utcnow()
        if rev['created_at']:
            try:
                created_at_dt = datetime.strptime(rev['created_at'], '%Y-%m-%d %H:%M:%S')
            except Exception:
                pass
                
        db.collection('reviews').document(rev_id).set({
            'product_id': str(rev['product_id']),
            'reviewer_name': rev['reviewer_name'],
            'rating': rev['rating'],
            'review_text': rev['review_text'],
            'status': rev['status'],
            'created_at': created_at_dt,
            'display_order': rev.get('display_order', 0)
        })
    print(f"Migrated {len(rev_rows)} reviews.")

    # Touch global update log to initialize
    now = datetime.utcnow().isoformat()
    db.collection('catalogue_updates').document('global').set({
        'last_updated': now
    })
    print("Catalogue updates global log initialized.")

    sqlite_conn.close()
    print("All collections migrated successfully to Firebase Firestore!")

if __name__ == '__main__':
    migrate()
