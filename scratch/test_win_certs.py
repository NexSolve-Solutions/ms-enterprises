import ssl
import os

try:
    stores = ["ROOT", "CA", "MY"]
    for store_name in stores:
        count = 0
        encodings = set()
        for cert, encoding, trust in ssl.enum_certificates(store_name):
            count += 1
            encodings.add(encoding)
        print(f"Store: {store_name}, Count: {count}, Encodings: {list(encodings)}")
except Exception as e:
    print(f"Failed to enumerate certificates: {e}")
