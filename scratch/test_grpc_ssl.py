import os
import certifi

path = certifi.where()
exists = os.path.exists(path)
size = os.path.getsize(path) if exists else 0
print(f"Path: {path}")
print(f"Exists: {exists}")
print(f"Size: {size} bytes")

# Read first few lines of cacert.pem
if exists:
    with open(path, 'r') as f:
        print("First 10 lines of certs:")
        for _ in range(10):
            print(f.readline().strip())
