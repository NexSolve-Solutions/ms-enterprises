import sqlite3
import os

def update_insta():
    db_path = 'instance/catalogue.db'
    if not os.path.exists(db_path):
        print("Database not found.")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    new_url = 'https://www.instagram.com/msenterprises.rjp?igsh=MXV5bHB6Yzdicjk1dA=='
    cursor.execute("UPDATE settings SET instagram_url = ?", (new_url,))
    conn.commit()
    
    # Let's verify the updated values
    cursor.execute("SELECT instagram_url, facebook_url, youtube_url FROM settings")
    row = cursor.fetchone()
    print("Updated social URLs in database:")
    print(f"Instagram: {row[0]}")
    print(f"Facebook: {row[1]}")
    print(f"YouTube: {row[2]}")
    conn.close()

if __name__ == '__main__':
    update_insta()
