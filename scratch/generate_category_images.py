import os
import requests
import uuid
import urllib.parse
from dotenv import load_dotenv

load_dotenv()
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')

# Use Supabase Client for DB update
from supabase import create_client, Client
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Use REST for Storage because python client storage is sometimes tricky
def upload_to_storage(image_bytes, file_name):
    headers = {
        'apikey': SUPABASE_KEY,
        'Authorization': f'Bearer {SUPABASE_KEY}',
        'Content-Type': 'image/jpeg'
    }
    url = f"{SUPABASE_URL}/storage/v1/object/products/{file_name}"
    res = requests.post(url, headers=headers, data=image_bytes)
    if res.status_code == 200:
        return f"{SUPABASE_URL}/storage/v1/object/public/products/{file_name}"
    return None

def generate_image(prompt):
    encoded_prompt = urllib.parse.quote(prompt)
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=800&height=800&nologo=true"
    res = requests.get(url)
    if res.status_code == 200:
        return res.content
    return None

# Mapping of categories to specific prompts to ensure high-quality premium results
prompts = {
    'Sofas': 'premium modern sofa in a stylish luxury living room, beautiful interior design, high resolution, soft lighting',
    'Beds': 'elegant premium bed in a modern luxury bedroom, clean aesthetic, high quality, soft lighting',
    'Dining Sets': 'modern premium dining table and chairs in an elegant dining room, luxury home interior, well lit',
    'Office Furniture': 'professional modern office desk and ergonomic chair setup, corporate luxury, clean workspace, well lit',
    'Wardrobes': 'modern premium wardrobe cabinet in a luxury bedroom, clean minimal design, high quality interior',
    'Tables': 'elegant premium coffee table in a modern living room, luxury furniture, bright interior',
    'Chairs': 'stylish premium accent chair in a beautiful modern room, luxury furniture, soft lighting',
    'Decor & Lighting': 'elegant interior decor accessories and modern premium lighting fixtures in a luxury home, soft warm light',
    'Storage Cabinets': 'modern premium wooden storage cabinet in an elegant hallway, luxury furniture, clean aesthetic',
    'Mattresses': 'premium luxury mattress on a bed frame, clean white bedroom setting, comfortable and elegant',
    'Outdoor Furniture': 'luxury outdoor patio furniture seating setup, sunny beautiful garden, premium quality',
    'Home Office': 'modern elegant home office setup with wooden desk and premium chair, luxury residential workspace'
}

def main():
    res = supabase.table('categories').select('*').execute()
    categories = res.data

    for cat in categories:
        name = cat['name']
        current_img = cat.get('image_url', '')

        # Check if it needs generation. 
        # We skip if it already uses a supabase storage URL, OR if it's one of the known good local files.
        # "If a category already has a good valid image, keep it."
        # Known good ones: lumbar_covers.webp, pillow_covers.webp, sofa_covers.webp
        
        is_good_local = any(g in current_img for g in ['lumbar_covers', 'pillow_covers', 'sofa_covers'])
        
        if current_img.startswith('http') and 'supabase.co' in current_img:
            print(f"Skipping {name}, already has Supabase URL: {current_img}")
            continue
            
        if is_good_local:
            print(f"Uploading existing good local image for {name}...")
            # We must upload the local file to Supabase Storage
            local_path = os.path.join('static', 'uploads', 'categories', os.path.basename(current_img))
            if os.path.exists(local_path):
                with open(local_path, 'rb') as f:
                    img_bytes = f.read()
                file_name = f"{cat['slug']}_{uuid.uuid4().hex[:6]}.jpg" # Changed to .jpg to avoid content type mismatch since we uploaded as image/jpeg
                public_url = upload_to_storage(img_bytes, file_name)
                if public_url:
                    supabase.table('categories').update({'image_url': public_url}).eq('id', cat['id']).execute()
                    print(f"Updated {name} with uploaded local image: {public_url}")
            continue

        prompt = prompts.get(name, f'premium modern {name.lower()}, luxury furniture, elegant aesthetic, clean background')
        print(f"Generating image for {name}...")
        img_bytes = generate_image(prompt)
        
        if img_bytes:
            file_name = f"{cat['slug']}_{uuid.uuid4().hex[:6]}.jpg"
            public_url = upload_to_storage(img_bytes, file_name)
            if public_url:
                supabase.table('categories').update({'image_url': public_url}).eq('id', cat['id']).execute()
                print(f"Updated {name} with new generated image: {public_url}")
            else:
                print(f"Failed to upload {name}")
        else:
            print(f"Failed to generate {name}")

if __name__ == '__main__':
    main()
