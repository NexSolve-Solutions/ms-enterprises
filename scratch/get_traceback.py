import requests
import re

url = "http://127.0.0.1:5000/"
try:
    r = requests.get(url, timeout=5)
    print(f"Status Code: {r.status_code}")
    if r.status_code == 500:
        # Search for lines that show app.py or templates
        lines = r.text.split('\n')
        print("--- EXTRACTED TRACEBACK PATHS ---")
        for i, line in enumerate(lines):
            if 'app.py' in line or 'templates' in line or 'TypeError' in line:
                # print 3 lines before and after
                start = max(0, i - 2)
                end = min(len(lines), i + 3)
                print(f"\n--- Around line {i} ---")
                for j in range(start, end):
                    # Strip HTML tags
                    clean_l = re.sub('<[^<]+?>', '', lines[j]).strip()
                    if clean_l:
                        print(f"{j}: {clean_l}")
except Exception as e:
    print(f"Failed: {e}")
