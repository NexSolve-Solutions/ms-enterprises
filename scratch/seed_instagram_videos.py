import sqlite3

def seed_instagram_videos():
    conn = sqlite3.connect('instance/catalogue.db')
    cursor = conn.cursor()
    
    # Clear old testimonials
    cursor.execute("DELETE FROM video_testimonials")
    
    # 7 Instagram reels to seed
    videos = [
        (
            'Naveen Kumar G.',
            'https://www.instagram.com/reel/DZAQDLJTXeM/embed/',
            '/static/uploads/vid_thumb1.webp',
            'Affordable and extremely good quality wooden modular furniture. Handled the delivery and installation with great care in Rajampet.',
            'active',
            1
        ),
        (
            'Sajid Saju',
            'https://www.instagram.com/reel/DZpcvgEo7eK/embed/',
            '/static/uploads/vid_thumb2.webp',
            'Very helpful staff who guided us to choose the right cot size and sofa configuration. Delivery was super quick!',
            'active',
            2
        ),
        (
            'Raja Sekhar',
            'https://www.instagram.com/reel/DYwxF7bKj8x/embed/',
            '/static/uploads/vid_thumb1.webp',
            'Premium wardrobes at reasonable prices. The team took extra effort to customized it exactly according to our room dimensions.',
            'active',
            3
        ),
        (
            'Anil Kumar',
            'https://www.instagram.com/reel/DYcKwKaqoxq/embed/',
            '/static/uploads/vid_thumb2.webp',
            'Bought a premium king-size bed and modern side tables. Quality of the teak wood and finishing is outstanding.',
            'active',
            4
        ),
        (
            'Kavya Gadela',
            'https://www.instagram.com/reel/DYHopaQobz_/embed/',
            '/static/uploads/vid_thumb1.webp',
            'Absolutely in love with the luxury recliner sofa set. Super soft fabrics and solid framing.',
            'active',
            5
        ),
        (
            'Rahul Verma',
            'https://www.instagram.com/reel/DXRwHQ2zBRs/embed/',
            '/static/uploads/vid_thumb2.webp',
            'Excellent professional office setup. Perfect heights for working and very comfortable materials.',
            'active',
            6
        ),
        (
            'Harish Naidu',
            'https://www.instagram.com/reel/DV0zAiQz1w6/embed/',
            '/static/uploads/vid_thumb1.webp',
            'Beautiful solid wood dining table set. Perfect color finish matching our dining hall interiors.',
            'active',
            7
        )
    ]
    
    for v in videos:
        cursor.execute("""
            INSERT INTO video_testimonials (customer_name, video_url, thumbnail_url, review_text, status, display_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, v)
        
    conn.commit()
    conn.close()
    print("Successfully seeded 7 Instagram customer spotlight videos!")

if __name__ == '__main__':
    seed_instagram_videos()
