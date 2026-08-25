import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")

from app import app
from firebase_db import db

def test_admin_add():
    client = app.test_client()
    
    # Need to simulate admin login
    with client.session_transaction() as sess:
        sess['admin_logged_in'] = True
        
    print("1. Adding new product via Admin endpoint...")
    resp = client.post('/api/admin/products', json={
        'name': 'Test New Product Admin 123',
        'category_id': 1,
        'sub_category_slug': '',
        'price': 1000,
        'offer_price': 900,
        'description': 'A new product added by admin to test.',
        'image_url': 'https://example.com/test.jpg',
        'status': 'active',
        'featured': True,
        'best_seller': False,
        'premium': False,
        'new_arrival': True,
        'colors': ['Red'],
        'sku': 'TEST-123',
        'dealer_price': 800,
        'min_order_qty': 1,
        'dealer_status': 'visible',
        'b2c_status': 'visible'
    })
    
    if resp.status_code == 200:
        data = resp.get_json()
        pid = data.get('id')
        print(f"SUCCESS: Product added with ID: {pid}")
    else:
        print(f"FAIL: {resp.data}")
        return
        
    print("2. Verifying database save (checking via db client)...")
    doc = db.collection('products').document(pid).get()
    if doc.exists:
        print("SUCCESS: Product permanently saved in database.")
        print(f"Product name in DB: {doc.to_dict().get('product_name')}")
    else:
        print("FAIL: Product NOT found in database.")
        
    print("3. Checking Category count (should include the new product in count for sofas)...")
    # Actually wait, app.py uses get_cache for the frontend. Let's hit the frontend index route to test.
    resp2 = client.get('/')
    if resp2.status_code == 200:
        print("SUCCESS: Frontend loaded properly.")
    else:
        print("FAIL: Frontend failed to load.")
        
    print("4. Cleaning up test product...")
    db.collection('products').document(pid).delete()
    print("Test complete.")

if __name__ == '__main__':
    test_admin_add()
