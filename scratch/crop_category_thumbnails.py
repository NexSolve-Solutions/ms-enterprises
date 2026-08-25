import os
from PIL import Image

def crop_center(image_path, output_path, size=(300, 300)):
    if not os.path.exists(image_path):
        print(f"Warning: {image_path} does not exist. Skipping.")
        return False
        
    try:
        img = Image.open(image_path)
        width, height = img.size
        
        # Crop to square
        min_dim = min(width, height)
        left = (width - min_dim) / 2
        top = (height - min_dim) / 2
        right = (width + min_dim) / 2
        bottom = (height + min_dim) / 2
        
        img_cropped = img.crop((left, top, right, bottom))
        img_resized = img_cropped.resize(size, Image.Resampling.LANCZOS)
        
        img_resized.save(output_path, 'WEBP', quality=85)
        print(f"Successfully created cropped category thumbnail: {output_path} from {image_path}")
        return True
    except Exception as e:
        print(f"Error cropping {image_path} to {output_path}: {e}")
        return False

def make_thumbnails():
    mappings = {
        'static/uploads/cat_beds.webp': 'static/uploads/prod_generic_2.webp',
        'static/uploads/cat_dining.webp': 'static/uploads/prod_generic_3.webp',
        'static/uploads/cat_office.webp': 'static/uploads/prod_generic_4.webp',
        'static/uploads/cat_home_office.webp': 'static/uploads/prod_generic_4.webp',
        'static/uploads/cat_decor.webp': 'static/uploads/spot_decor.webp',
        'static/uploads/cat_chairs.webp': 'static/uploads/prod_ms-cloud-ergonomic-recliner-chair_1.webp',
        'static/uploads/cat_tables.webp': 'static/uploads/spot_office.webp',
        'static/uploads/cat_outdoor.webp': 'static/uploads/prod_generic_3.webp',
        'static/uploads/cat_storage.webp': 'static/uploads/prod_generic_2.webp',
        'static/uploads/cat_mattresses.webp': 'static/uploads/prod_generic_2.webp'
    }
    
    for dest, src in mappings.items():
        crop_center(src, dest)

if __name__ == '__main__':
    make_thumbnails()
