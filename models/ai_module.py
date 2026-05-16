import os
import json
import io
import random
from PIL import Image

try:
    from google.cloud import vision
    from google.oauth2 import service_account
except ImportError:
    vision = None
    service_account = None

# Setup Firebase credential path
cred_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'firebase-key.json')

def compress_image(image_path, quality=50):
    try:
        # Fixed bug: replace() would replace all dots in the path. Using splitext is safer.
        root, ext = os.path.splitext(image_path)
        compressed_path = f"{root}_compressed{ext}"
        
        img = Image.open(image_path)
        img.verify() # Ensure valid image
        
        # Reload after verify, convert to RGB for JPG format
        img = Image.open(image_path).convert('RGB')
        img.save(compressed_path, "JPEG", optimize=True, quality=quality)
        return compressed_path
    except Exception as e:
        print(f"Vision Compression failed: {e}")
        return image_path

def detect_scrap_type(image_path=None):
    if not image_path or not os.path.exists(cred_path):
        print("Missing Image or Firebase Vision API credentials!")
        return {'category': 'unknown', 'confidence': 0.0, 'estimated_price_per_kg': 0.0, 'labels': []}

    try:
        if vision is None or service_account is None:
            raise Exception("Google Cloud Vision SDK is not installed.")

        # Initialize Google Vision Client using Firebase credentials
        credentials = service_account.Credentials.from_service_account_file(cred_path)
        client = vision.ImageAnnotatorClient(credentials=credentials)
        
        # Compress image for performance before API call
        compressed_path = compress_image(image_path)
        
        # Read the file
        with io.open(compressed_path, 'rb') as image_file:
            content = image_file.read()
        image = vision.Image(content=content)
        
        # Call Google Cloud Vision API Label Detection
        response = client.label_detection(image=image)
        
        if response.error.message:
            raise Exception(response.error.message)
            
        labels = response.label_annotations
        detected_labels = []
        top_confidence = 0.0
        detected_category = 'unknown'
        
        # Predefined categories mapping
        category_map = {
            'plastic': ['plastic', 'bottle', 'container', 'packaging', 'polyethylene'],
            'metal': ['metal', 'can', 'steel', 'aluminum', 'iron', 'brass'],
            'paper': ['paper', 'cardboard', 'newspaper', 'paperboard'],
            'glass': ['glass', 'bottle', 'jar'],
            'e-waste': ['electronics', 'computer', 'circuit', 'cable', 'battery', 'device']
        }
        
        # Map labels to our system based on confidence
        for label in labels:
            lbl_desc = label.description.lower()
            lbl_score = label.score * 100 # percentage
            detected_labels.append(lbl_desc)
            
            if detected_category == 'unknown':
                for cat, keywords in category_map.items():
                    # Simple heuristic match
                    if any(kw in lbl_desc for kw in keywords) or lbl_desc in cat:
                        detected_category = cat
                        top_confidence = lbl_score
                        break
                        
        # Default price
        price_map = {'plastic': 5, 'metal': 10, 'paper': 3, 'e-waste': 20, 'glass': 2, 'cardboard': 4, 'unknown': 0}
        
        # Cleanup compressed file securely
        if compressed_path != image_path and os.path.exists(compressed_path):
            os.remove(compressed_path)

        return {
            'category': detected_category,
            'confidence': top_confidence,
            'estimated_price_per_kg': price_map.get(detected_category, 0),
            'labels': detected_labels
        }
        
    except Exception as e:
        print(f"Google Vision API Error: {e}")
        return {'category': 'unknown', 'confidence': 0.0, 'estimated_price_per_kg': 0.0, 'labels': []}

def mock_detect():
    categories = [
        {'name': 'plastic', 'price_per_kg': 15.0},
        {'name': 'metal', 'price_per_kg': 40.0},
        {'name': 'paper', 'price_per_kg': 10.0},
        {'name': 'e-waste', 'price_per_kg': 150.0}
    ]
    selected = random.choice(categories)
    confidence = round(random.uniform(85.0, 99.5), 1)
    
    return {
        'category': selected['name'],
        'confidence': confidence,
        'estimated_price_per_kg': selected['price_per_kg'],
        'labels': ['mock-data']
    }
