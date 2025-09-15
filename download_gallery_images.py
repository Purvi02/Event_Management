import os
import requests
from urllib.parse import urlparse

# Create gallery directory if it doesn't exist
os.makedirs('media/gallery', exist_ok=True)

# List of gallery images with their URLs
gallery_images = [
    {
        'filename': 'mehendi1.jpg',
        'url': 'https://images.unsplash.com/photo-1518621736915-f3b1c41bfd00?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80'
    },
    {
        'filename': 'mehendi2.jpg',
        'url': 'https://images.unsplash.com/photo-1518621736915-f3b1c41bfd00?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80'
    },
    {
        'filename': 'wedding1.jpg',
        'url': 'https://images.unsplash.com/photo-1518621736915-f3b1c41bfd00?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80'
    },
    {
        'filename': 'wedding2.jpg',
        'url': 'https://images.unsplash.com/photo-1518621736915-f3b1c41bfd00?ixlib=rb-1.2.1&auto=format&fit=crop&w=1000&q=80'
    }
]

def download_image(url, filename):
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        filepath = os.path.join('media/gallery', filename)
        with open(filepath, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        print(f"Successfully downloaded {filename}")
    except Exception as e:
        print(f"Error downloading {filename}: {str(e)}")

# Download all images
for image in gallery_images:
    download_image(image['url'], image['filename'])

print("Gallery image download completed!") 