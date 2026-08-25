import os
import sqlite3
from PIL import Image, ImageDraw

def apply_left_gradient(image_path, output_path, max_alpha=230, start_fade_pct=0.25, end_fade_pct=0.65):
    # If the path starts with /static/, map it to local filesystem
    local_path = image_path
    if image_path.startswith('/static/'):
        local_path = image_path[1:].replace('/', os.sep)
        
    if not os.path.exists(local_path):
        print(f"Error: {local_path} does not exist.")
        return False
        
    try:
        # Load image and convert to RGBA
        img = Image.open(local_path).convert("RGBA")
        width, height = img.size
        
        # Create gradient overlay
        overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        
        start_fade_x = int(width * start_fade_pct)
        end_fade_x = int(width * end_fade_pct)
        
        for x in range(width):
            if x < start_fade_x:
                # Fully dark/smoky overlay zone on the far left for copy readability
                alpha = max_alpha
            elif x < end_fade_x:
                # Smooth linear transition from max_alpha to 0
                pct = (x - start_fade_x) / (end_fade_x - start_fade_x)
                alpha = int(max_alpha * (1.0 - pct))
            else:
                # Fully transparent zone to reveal the premium furniture on the right
                alpha = 0
                
            # Draw a 1-pixel wide vertical line with the calculated alpha
            draw.line([(x, 0), (x, height)], fill=(18, 18, 18, alpha))
            
        # Composite the overlay onto the original image
        img_composited = Image.alpha_composite(img, overlay)
        
        # Convert back to RGB and save back to the same format or WebP
        img_final = img_composited.convert("RGB")
        
        # Determine saving format based on original file extension
        ext = os.path.splitext(local_path)[1].lower()
        if ext in ['.jpg', '.jpeg']:
            img_final.save(local_path, "JPEG", quality=90)
        else:
            img_final.save(local_path, "WEBP", quality=90)
            
        print(f"Successfully applied clean left vignette gradient to: {local_path}")
        return True
    except Exception as e:
        print(f"Error applying gradient to {local_path}: {e}")
        return False

def main():
    # Fetch active banner images from database
    db_path = 'instance/catalogue.db'
    if not os.path.exists(db_path):
        print("Database not found.")
        return
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT image_url FROM hero_banners")
    rows = cursor.fetchall()
    conn.close()
    
    # Apply to all active banners in database
    for row in rows:
        image_url = row[0]
        apply_left_gradient(image_url, image_url)
        
    # Also ensure the default static webp files are processed
    defaults = [
        'static/uploads/hero_banner1.webp',
        'static/uploads/hero_banner2.webp',
        'static/uploads/hero_banner3.webp'
    ]
    for path in defaults:
        apply_left_gradient(path, path)

if __name__ == '__main__':
    main()
