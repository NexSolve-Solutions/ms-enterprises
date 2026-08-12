import os
import threading
from datetime import datetime
import certifi

def configure_grpc_ssl():
    import ssl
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
        
    project_dir = os.path.dirname(os.path.abspath(__file__))
    cert_path = os.path.join(project_dir, "wincerts.pem").replace("\\", "/")
    with open(cert_path, "w", encoding="utf-8") as f:
        f.write(pem_certs)
        
    os.environ["GRPC_DEFAULT_SSL_ROOTS_FILE_PATH"] = cert_path
    print(f"GRPC_DEFAULT_SSL_ROOTS_FILE_PATH set to {cert_path}")

configure_grpc_ssl()

import firebase_admin
from firebase_admin import credentials, firestore

# Lock for thread-safety in Flask
_cache_lock = threading.Lock()

# Global cache variables
_cache = {}
_last_update_check = None

# Initialize Firebase Admin SDK
CRED_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'firebase-credentials.json')

if not firebase_admin._apps:
    cred = credentials.Certificate(CRED_PATH)
    firebase_admin.initialize_app(cred)

db = firestore.client()

def clean_id(doc_id):
    try:
        if str(doc_id).isdigit():
            return int(doc_id)
    except Exception:
        pass
    return doc_id

def force_reload_cache():
    """Reads all collections from Firestore and updates the server-side memory cache."""
    global _cache
    with _cache_lock:
        print("[Firebase Cache] Reloading all Firestore collections into memory...")
        
        # 1. Settings (Global configuration)
        settings_ref = db.collection('settings').document('global').get()
        settings = settings_ref.to_dict() if settings_ref.exists else {}
        
        # 2. Categories
        categories = []
        for doc in db.collection('categories').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            categories.append(d)
        # Sort categories by display_order
        categories.sort(key=lambda x: x.get('display_order', 0))
            
        # 3. Subcategories
        subcategories = []
        for doc in db.collection('subcategories').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            subcategories.append(d)
        # Sort subcategories by display_order
        subcategories.sort(key=lambda x: x.get('display_order', 0))
            
        # 4. Products (including denormalized nested images and variants lists)
        products = []
        for doc in db.collection('products').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            d['wishlist_count'] = d.get('wishlist_count', 0)
            d['cart_count'] = d.get('cart_count', 0)
            
            # Dealer Portal defaults
            d['dealer_prices'] = d.get('dealer_prices', {'default': 0.0})
            if not isinstance(d['dealer_prices'], dict):
                d['dealer_prices'] = {'default': 0.0}
            if 'default' not in d['dealer_prices']:
                d['dealer_prices']['default'] = 0.0
            d['dealer_status'] = d.get('dealer_status', 'visible')

            # Format datetime to iso format string for stability
            if 'created_at' in d and hasattr(d['created_at'], 'isoformat'):
                d['created_at'] = d['created_at'].isoformat()
            products.append(d)
            
        # Sort products by display_order, then by created_at desc
        products.sort(key=lambda x: (x.get('display_order', 0), x.get('created_at', '')), reverse=True)
            
        # 5. Hero Banners
        hero_banners = []
        for doc in db.collection('hero_banners').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            hero_banners.append(d)
        hero_banners.sort(key=lambda x: x.get('display_order', 0))
            
        # 6. Offer Banners
        offer_banners = []
        for doc in db.collection('offer_banners').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            offer_banners.append(d)
        offer_banners.sort(key=lambda x: x.get('display_order', 0))
            
        # 7. Trust Badges
        trust_badges = []
        for doc in db.collection('trust_badges').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            trust_badges.append(d)
        trust_badges.sort(key=lambda x: x.get('display_order', 0))
            
        # 8. Testimonials
        testimonials = []
        for doc in db.collection('testimonials').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            testimonials.append(d)
        testimonials.sort(key=lambda x: x.get('display_order', 0))
            
        # 9. Video Testimonials
        video_testimonials = []
        for doc in db.collection('video_testimonials').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            video_testimonials.append(d)
        video_testimonials.sort(key=lambda x: x.get('display_order', 0))

        # 10. Category Hero Banners
        category_hero_banners = []
        for doc in db.collection('category_hero_banners').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            category_hero_banners.append(d)

        # 11. Category Offer Banners
        category_offer_banners = []
        for doc in db.collection('category_offer_banners').stream():
            d = doc.to_dict()
            d['id'] = clean_id(doc.id)
            category_offer_banners.append(d)
            
        # Save into global cache
        _cache = {
            'settings': settings,
            'categories': categories,
            'subcategories': subcategories,
            'products': products,
            'hero_banners': hero_banners,
            'offer_banners': offer_banners,
            'trust_badges': trust_badges,
            'testimonials': testimonials,
            'video_testimonials': video_testimonials,
            'category_hero_banners': category_hero_banners,
            'category_offer_banners': category_offer_banners
        }
        print(f"[Firebase Cache] Successfully loaded {len(products)} products, {len(categories)} categories, and settings.")

_last_check_time = None

def check_and_sync_cache():
    """Compares the local cache timestamp with the firestore catalogue_updates log.
    Reloads all data if a remote change has occurred."""
    global _last_update_check, _last_check_time
    now = datetime.now()
    if _cache and _last_check_time and (now - _last_check_time).total_seconds() < 5.0:
        return
    _last_check_time = now
    try:
        update_ref = db.collection('catalogue_updates').document('global').get()
        if update_ref.exists:
            remote_time = update_ref.to_dict().get('last_updated')
            if remote_time:
                if not _cache or _last_update_check != remote_time:
                    _last_update_check = remote_time
                    force_reload_cache()
        else:
            if not _cache:
                force_reload_cache()
    except Exception as e:
        print(f"[Firebase Cache] Sync warning: {e}. Falling back to default force load.")
        if not _cache:
            force_reload_cache()

def get_cache(key):
    """Safely retrieves a collection from the memory cache."""
    check_and_sync_cache()
    return _cache.get(key, [])

def get_settings():
    """Safely retrieves global settings dict."""
    check_and_sync_cache()
    return _cache.get('settings', {})

def touch_catalogue_update():
    """Modifies the firestore last_updated timestamp to alert all server cache instances and clients."""
    try:
        now = datetime.utcnow().isoformat()
        db.collection('catalogue_updates').document('global').set({
            'last_updated': now
        })
        global _last_update_check
        _last_update_check = now
        force_reload_cache()
    except Exception as e:
        print(f"[Firebase Admin] Error touching updates log: {e}")

# Real-time synchronization support using Firestore on_snapshot
import queue

class MessageAnnouncer:
    def __init__(self):
        self.listeners = []

    def listen(self):
        q = queue.Queue(maxsize=10)
        self.listeners.append(q)
        return q

    def announce(self, msg):
        for i in reversed(range(len(self.listeners))):
            try:
                self.listeners[i].put_nowait(msg)
            except queue.Full:
                pass
            except Exception:
                self.listeners.pop(i)

product_announcer = MessageAnnouncer()
_listener_initialized = False

def start_products_listener():
    global _listener_initialized
    if _listener_initialized:
        return
    _listener_initialized = True
    
    def on_products_snapshot(col_snapshot, changes, read_time):
        print(f"[Firebase Listener] Snapshot received with {len(col_snapshot)} products.")
        global _cache
        with _cache_lock:
            products = []
            for doc in col_snapshot:
                d = doc.to_dict()
                d['id'] = clean_id(doc.id)
                d['wishlist_count'] = d.get('wishlist_count', 0)
                d['cart_count'] = d.get('cart_count', 0)
                
                # B2B tier prices
                d['dealer_prices'] = d.get('dealer_prices', {'default': 0.0})
                if not isinstance(d['dealer_prices'], dict):
                    d['dealer_prices'] = {'default': 0.0}
                if 'default' not in d['dealer_prices']:
                    d['dealer_prices']['default'] = 0.0
                d['dealer_status'] = d.get('dealer_status', 'visible')

                if 'created_at' in d and hasattr(d['created_at'], 'isoformat'):
                    d['created_at'] = d['created_at'].isoformat()
                if 'updated_at' in d and hasattr(d['updated_at'], 'isoformat'):
                    d['updated_at'] = d['updated_at'].isoformat()
                products.append(d)
                
            # Sort products
            products.sort(key=lambda x: (x.get('display_order', 0), x.get('created_at', '')), reverse=True)
            _cache['products'] = products
            
        print("[Firebase Listener] In-memory products cache updated from snapshot.")
        product_announcer.announce("update")

    db.collection('products').on_snapshot(on_products_snapshot)
    print("[Firebase Listener] Firestore products on_snapshot listener active.")

# Start listener on import
start_products_listener()
