import os
import requests
from urllib.parse import urlparse

def download_image(url, filename):
    response = requests.get(url)
    if response.status_code == 200:
        with open(filename, 'wb') as f:
            f.write(response.content)
        print(f"Downloaded: {filename}")
    else:
        print(f"Failed to download: {filename}")

# Create media/gallery directory if it doesn't exist
os.makedirs('media/gallery', exist_ok=True)

# Sample image URLs for different categories
images = {
    # Wedding Images
    'wedding1.jpg': 'https://images.unsplash.com/photo-1519225421980-715cb0215aed',
    'wedding2.jpg': 'https://images.unsplash.com/photo-1511795409834-ef04bbd61622',
    
    # Engagement Images
    'engagement1.jpg': 'https://images.unsplash.com/photo-1515934751635-c81c6bc9a2d8',
    'engagement2.jpg': 'https://images.unsplash.com/photo-1508435234994-67cfd7690508',
    
    # Mehendi Images
    'mehendi1.jpg': 'https://images.unsplash.com/photo-1595631425670-10c0a4f6fb94',
    'mehendi2.jpg': 'https://images.unsplash.com/photo-1595631425670-10c0a4f6fb94',
    
    # Haldi Images
    'haldi1.jpg': 'https://images.unsplash.com/photo-1583225214464-9296029427aa',
    'haldi2.jpg': 'https://images.unsplash.com/photo-1583225214464-9296029427aa',
    
    # Birthday Images
    'birthday1.jpg': 'https://images.unsplash.com/photo-1530103862676-de8c9debad1d',
    'birthday2.jpg': 'https://images.unsplash.com/photo-1464349095431-e9a21285b5f3',
    
    # Anniversary Images
    'anniversary1.jpg': 'https://images.unsplash.com/photo-1522673607200-164d1b6ce486',
    'anniversary2.jpg': 'https://images.unsplash.com/photo-1522673607200-164d1b6ce486',
    
    # Baby Shower Images
    'babyshower1.jpg': 'https://images.unsplash.com/photo-1544776193-352d25ca82cd',
    'babyshower2.jpg': 'https://images.unsplash.com/photo-1544776193-352d25ca82cd',
    
    # Corporate Images
    'corporate1.jpg': 'https://images.unsplash.com/photo-1515187029135-18ee286d815b',
    'corporate2.jpg': 'https://images.unsplash.com/photo-1505373877841-8d25f7d46678'
}

# Download each image
for filename, url in images.items():
    filepath = os.path.join('media/gallery', filename)
    download_image(url, filepath) 