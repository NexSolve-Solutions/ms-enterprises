import os
import requests
import uuid
import urllib.parse
from dotenv import load_dotenv

load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

from supabase import create_client, Client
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

def generate_image(prompt):
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1200&height=1200&nologo=true"
    res = requests.get(url)
    if res.status_code == 200:
        return res.content
    return None

prompts = {
    'spot_sofa': 'premium Chesterfield and L-shaped sofa in a luxurious elegant living room, high quality interior design, soft lighting, realistic',
    'spot_dining': 'elegant Italian marble dining table with luxury dining chairs in a premium dining room, beautiful modern interior, high quality, realistic',
    'spot_bed': 'modern hydraulic storage bed in a realistic premium bedroom, luxury hotel room aesthetic, warm lighting, elegant',
    'spot_office': 'ergonomic executive desk and modern office chair in a realistic premium luxury home office, large windows, professional aesthetic',
    'spot_decor': 'premium decorative vases, elegant sculptures and modern floor lamps in a stylish interior, luxury home accents, soft warm light',
    'festive_promo': 'premium festive home interior featuring a luxury dining table, elegant sofa, accent chairs, warm festive lighting, tasteful gold accents, with a very elegant tasteful "40% OFF" text badge integrated into the design, premium furniture brand campaign photography'
}

def main():
    results = {}
    for key, prompt in prompts.items():
        print(f"Generating {key}...")
        img_bytes = generate_image(prompt)
        if img_bytes:
            file_name = f"{key}_{uuid.uuid4().hex[:6]}.jpg"
            public_url = upload_to_storage(img_bytes, file_name)
            if public_url:
                print(f"Uploaded {key}: {public_url}")
                results[key] = public_url
            else:
                print(f"Failed to upload {key}")
        else:
            print(f"Failed to generate {key}")
            
    print("\n--- URL Mapping ---")
    for k, v in results.items():
        print(f"{k} = {v}")

    # Update the festive promo in DB
    if 'festive_promo' in results:
        res = supabase.table('offer_banners').update({'image_url': results['festive_promo']}).eq('id', 1).execute()
        print("Updated festive_promo in database.")

if __name__ == '__main__':
    main()
