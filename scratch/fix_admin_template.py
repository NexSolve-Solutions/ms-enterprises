path = 'templates/admin.html'
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace sorting line
old_line = "products|sort(attribute='wishlist_count', default=0, reverse=True)"
new_line = "products|sort(attribute='wishlist_count', reverse=True)"

if old_line in content:
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content.replace(old_line, new_line))
    print("Fixed Jinja sort syntax in admin.html!")
else:
    print("Error: Target line not found.")
