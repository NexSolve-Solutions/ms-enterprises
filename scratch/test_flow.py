import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")
import uuid
import json

from app import app
from firebase_db import db

def run_tests():
    client = app.test_client()
    print("Testing End-to-end Flow...")
    
    # 1. Test Cart Persistence (add item)
    print("1. Adding item to cart...")
    resp = client.post('/api/cart/add', json={
        'product_id': '1',
        'quantity': 2,
        'variant_id': None
    })
    
    # We should get mse_cart_id cookie
    cookies = resp.headers.getlist('Set-Cookie')
    mse_cookie = None
    for c in cookies:
        if 'mse_cart_id' in c:
            mse_cookie = c.split(';')[0].split('=')[1]
            break
            
    if not mse_cookie:
        print("FAIL: No mse_cart_id cookie set.")
    else:
        print(f"SUCCESS: Cart session cookie set: {mse_cookie}")
    
    # 2. Check Database for cart
    cart_docs = list(db.collection('cart_items').where('session_id', '==', mse_cookie).stream())
    print(f"Items in cart (DB): {len(cart_docs)}")
    
    # 3. Test Order Placement
    print("2. Placing order...")
    resp2 = client.post('/api/order/place', json={
        'fullName': 'Test User',
        'mobileNumber': '9999999999',
        'email': 'test@example.com',
        'deliveryAddress': '123 Test St',
        'pincode': '123456'
    })
    
    if resp2.status_code == 200:
        data = resp2.get_json()
        print(f"SUCCESS: Order placed. ID: {data.get('order_id')}")
        order_id = data.get('order_id')
    else:
        print(f"FAIL: Order placement failed: {resp2.get_json()}")
        return
        
    # 4. Check Admin Order Status (Order should be 'Pending')
    print("3. Verifying initial order status...")
    doc = db.collection('orders').document(order_id).get()
    if doc.exists:
        print(f"SUCCESS: Order {order_id} exists in DB.")
        o_data = doc.to_dict()
        print(f"Status: {o_data.get('order_status')} (Expected: Pending)")
    else:
        print("FAIL: Order not found in DB.")
        
    # 5. Profile Sync
    print("4. Testing Profile Sync by Mobile...")
    resp3 = client.post('/api/profile/sync-mobile', json={'mobile': '9999999999'})
    if resp3.status_code == 200:
        print("SUCCESS: Profile synced via Mobile.")
    else:
        print("FAIL: Profile sync via Mobile failed.")

    print("5. Testing Profile Sync by Order ID...")
    resp4 = client.post('/api/profile/sync-mobile', json={'mobile': order_id})
    if resp4.status_code == 200:
        print("SUCCESS: Profile synced via Order ID.")
    else:
        print("FAIL: Profile sync via Order ID failed.")
        
    # 6. Profile fetch
    print("6. Fetching Profile...")
    resp5 = client.get('/profile')
    if resp5.status_code == 200:
        if bytes(order_id, 'utf-8') in resp5.data:
            print("SUCCESS: Order ID is present in the Profile HTML.")
        else:
            print("FAIL: Order ID not found in Profile HTML.")
    
    # Clean up test order
    db.collection('orders').document(order_id).delete()
    print("Test cleanup complete.")

if __name__ == "__main__":
    run_tests()
