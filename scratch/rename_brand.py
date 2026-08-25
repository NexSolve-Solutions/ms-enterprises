import os

files_to_update = []
for root, dirs, files in os.walk('templates'):
    for file in files:
        if file.endswith('.html'):
            files_to_update.append(os.path.join(root, file))

for path in ['app.py', 'database.py', 'firebase_db.py']:
    files_to_update.append(path)

for path in files_to_update:
    if not os.path.exists(path):
        continue
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    new_content = content
    
    # Replace different text cases and URL-encoded variants
    new_content = new_content.replace("MS Enterprises", "MS Furniture Gallery")
    new_content = new_content.replace("MS ENTERPRISES", "MS FURNITURE GALLERY")
    new_content = new_content.replace("ms enterprises", "ms furniture gallery")
    new_content = new_content.replace("MS%20Enterprises", "MS%20Furniture%20Gallery")
    new_content = new_content.replace("MS%2520Enterprises", "MS%2520Furniture%2520Gallery")
    
    if new_content != content:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Replaced brand name in {path}")
