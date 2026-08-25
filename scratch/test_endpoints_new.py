import requests

print("=========================================")
print("Testing Flask Server Endpoints (Firestore)")
print("=========================================")

endpoints = [
    ("/", "Homepage"),
    ("/products", "Catalog Page"),
    ("/category/sofas", "Sofas Category"),
    ("/category/outdoor-furniture", "Outdoor Category"),
    ("/api/updates/check", "Updates Check API"),
    ("/api/search?q=Sofa", "Autocomplete Search API"),
    ("/about", "About Us Page"),
    ("/contact", "Contact Page")
]

all_ok = True
for path, name in endpoints:
    url = f"http://127.0.0.1:5000{path}"
    try:
        r = requests.get(url, timeout=5)
        print(f"[+] {name} ({path}) -> Status: {r.status_code}")
        if r.status_code != 200:
            all_ok = False
            # If 500, print snippet of HTML response
            if r.status_code == 500:
                print(r.text[:500])
    except Exception as e:
        print(f"[-] {name} ({path}) -> Connection Failed: {e}")
        all_ok = False

if all_ok:
    print("\n[+] Success! All web endpoints are responding perfectly.")
else:
    print("\n[-] Error: Some endpoints failed or returned errors.")
