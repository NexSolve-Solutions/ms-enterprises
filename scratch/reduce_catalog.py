import json
import os
import sys

# Ensure app path is available
sys.path.append(os.path.dirname(os.path.abspath(__file__)) + "/..")
from app import db

def reduce_catalog():
    print("1. Fetching current products...")
    all_products = list(db.collection('products').stream())
    print(f"Total products found: {len(all_products)}")
    
    products_data = [p.to_dict() for p in all_products]
    
    # Backup
    backup_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "backup_products_pre_reduction.json")
    with open(backup_path, 'w', encoding='utf-8') as f:
        json.dump(products_data, f, indent=2)
    print(f"Backup saved to: {backup_path}")
    
    print("\n2. Identifying referenced products from orders...")
    referenced_pids = set()
    orders = list(db.collection('orders').stream())
    for o in orders:
        o_dict = o.to_dict()
        items_json = o_dict.get('items_json', '[]')
        if items_json:
            try:
                items = json.loads(items_json)
                for item in items:
                    referenced_pids.add(str(item.get('product_id')))
            except:
                pass
                
    dealer_orders = list(db.collection('dealer_orders').stream())
    for o in dealer_orders:
        o_dict = o.to_dict()
        for item in o_dict.get('products', []):
            referenced_pids.add(str(item.get('product_id')))
            
    # Also check cart items just in case? The user said "Do not delete orders or cart records".
    cart_items = list(db.collection('cart_items').stream())
    for c in cart_items:
        c_dict = c.to_dict()
        referenced_pids.add(str(c_dict.get('product_id')))
        
    print(f"Total referenced product IDs: {len(referenced_pids)}")
    
    print("\n3. Selecting 120 products (10 per category)...")
    cats = list(db.collection('categories').stream())
    active_cat_ids = [c.id for c in cats if c.to_dict().get('status') == 'active']
    
    selected_pids = set()
    # Ensure referenced products that are currently active are selected if we want to keep them as part of the 120,
    # or just select 10 per category independently. Let's just select the best 10. 
    # If a referenced product is not in the top 10, it will just be soft-deleted.
    
    # Sort products by quality: has image, featured, best seller
    def prod_quality(p):
        score = 0
        img = p.get('image_url', '')
        if img and 'generic' not in img: score += 10
        if p.get('featured'): score += 5
        if p.get('best_seller'): score += 5
        if p.get('new_arrival'): score += 3
        if p.get('premium'): score += 5
        return score
        
    products_sorted = sorted(products_data, key=prod_quality, reverse=True)
    
    cat_selected_counts = {cid: 0 for cid in active_cat_ids}
    
    for p in products_sorted:
        cid = str(p.get('category_id'))
        pid = str(p.get('id'))
        if cid in cat_selected_counts and cat_selected_counts[cid] < 10:
            selected_pids.add(pid)
            cat_selected_counts[cid] += 1
            
    print(f"Total selected products to keep active: {len(selected_pids)}")
    
    print("\n4. Performing Deletions & Archiving...")
    deleted_count = 0
    archived_count = 0
    retained_count = len(selected_pids)
    
    for p in products_data:
        pid = str(p.get('id'))
        
        # If selected to be kept active, ensure status is active
        if pid in selected_pids:
            if p.get('status') != 'active':
                db.collection('products').document(pid).update({'status': 'active'})
            continue
            
        # If not selected, check if referenced
        if pid in referenced_pids:
            # Archive it
            db.collection('products').document(pid).update({'status': 'inactive'})
            archived_count += 1
        else:
            # Hard delete
            db.collection('products').document(pid).delete()
            deleted_count += 1
            
    print("\n--- FINAL REPORT ---")
    print(f"Original product count: {len(products_data)}")
    print(f"Final active product count: {retained_count}")
    print(f"Archived (inactive) count: {archived_count}")
    print(f"Deleted count: {deleted_count}")
    print(f"Referenced by historical/cart data: {len(referenced_pids)}")

if __name__ == '__main__':
    reduce_catalog()
