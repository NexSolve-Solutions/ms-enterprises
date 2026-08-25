import os
import requests
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
import urllib.parse
from dotenv import load_dotenv
from supabase import create_client, Client
import uuid

load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def upload_to_storage(image_bytes, file_name):
    headers = {
        'apikey': SUPABASE_KEY,
        'Authorization': f'Bearer {SUPABASE_KEY}',
        'Content-Type': 'image/jpeg'
    }
    url = f"{SUPABASE_URL}/storage/v1/object/products/highlights/{file_name}"
    res = requests.post(url, headers=headers, data=image_bytes)
    if res.status_code == 200:
        return f"{SUPABASE_URL}/storage/v1/object/public/products/highlights/{file_name}"
    print(f"Failed to upload {file_name}: {res.text}")
    return None

# The existing image URL
img_url = "https://hpgjdqiixpgiznaonmhi.supabase.co/storage/v1/object/public/products/highlights/festive_promo_99dd82.jpg"

response = requests.get(img_url)
img = Image.open(BytesIO(response.content)).convert("RGBA")

# Create a transparent overlay for the badge
overlay = Image.new('RGBA', img.size, (0,0,0,0))
draw = ImageDraw.Draw(overlay)

# Badge properties
badge_radius = 90
badge_center_x = img.width - badge_radius - 40
badge_center_y = badge_radius + 40

# Draw gold circle
gold_color = (212, 175, 55, 230) # RGBA
draw.ellipse((badge_center_x - badge_radius, badge_center_y - badge_radius,
              badge_center_x + badge_radius, badge_center_y + badge_radius), 
             fill=gold_color, outline=(255, 255, 255, 255), width=3)

# Load font
try:
    font_large = ImageFont.truetype("C:\\Windows\\Fonts\\arialbd.ttf", 46)
    font_small = ImageFont.truetype("C:\\Windows\\Fonts\\arialbd.ttf", 28)
except:
    font_large = ImageFont.load_default()
    font_small = ImageFont.load_default()

# Draw text "40%"
text1 = "40%"
text2 = "OFF"
bbox1 = draw.textbbox((0, 0), text1, font=font_large)
w1 = bbox1[2] - bbox1[0]
h1 = bbox1[3] - bbox1[1]

bbox2 = draw.textbbox((0, 0), text2, font=font_small)
w2 = bbox2[2] - bbox2[0]
h2 = bbox2[3] - bbox2[1]

# Position text
draw.text((badge_center_x - w1/2, badge_center_y - h1 - 5), text1, font=font_large, fill=(255, 255, 255, 255))
draw.text((badge_center_x - w2/2, badge_center_y + 5), text2, font=font_small, fill=(255, 255, 255, 255))

# Combine
final_img = Image.alpha_composite(img, overlay).convert("RGB")

# Save to bytes
out_io = BytesIO()
final_img.save(out_io, format='JPEG', quality=95)
out_bytes = out_io.getvalue()

file_name = f"festive_promo_badge_{uuid.uuid4().hex[:6]}.jpg"
public_url = upload_to_storage(out_bytes, file_name)

if public_url:
    print(f"Uploaded: {public_url}")
    supabase.table('offer_banners').update({'image_url': public_url}).eq('id', 1).execute()
    print("Updated database.")
else:
    print("Failed to upload.")
