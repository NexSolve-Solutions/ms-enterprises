import os
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import app
from flask import session

with app.test_request_context():
    # Mock admin session
    with app.test_client() as client:
        with client.session_transaction() as sess:
            sess['admin_logged_in'] = True
        
        # Request dashboard
        response = client.get('/admin')
        print(f"Admin Dashboard Load Status: {response.status_code}")
        if response.status_code == 200:
            print("[+] Success: Admin dashboard rendered without any template errors!")
        else:
            print(f"[-] Error: Status {response.status_code}")
            if response.status_code == 500:
                print(response.data.decode('utf-8')[:1000])
