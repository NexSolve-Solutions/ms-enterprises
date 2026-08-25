import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from firebase_db import get_cache
products = get_cache('products')
categories = get_cache('categories')
cat_counts = {}
for p in products:
    cid = str(p.get('category_id'))
    cat_counts[cid] = cat_counts.get(cid, 0) + 1
for c in categories:
    cid = str(c.get('id'))
    print(f"{c['name']} (ID: {cid}, slug: {c['slug']}): {cat_counts.get(cid, 0)} products")
