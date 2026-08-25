import urllib3
import requests
import ssl

print("Testing requests to https://firestore.googleapis.com...")
try:
    r = requests.get("https://firestore.googleapis.com")
    print(f"Requests Success! Status: {r.status_code}")
except Exception as e:
    print(f"Requests Failed: {e}")

try:
    http = urllib3.PoolManager()
    r = http.request('GET', 'https://firestore.googleapis.com')
    print(f"Urllib3 Success! Status: {r.status}")
except Exception as e:
    print(f"Urllib3 Failed: {e}")
