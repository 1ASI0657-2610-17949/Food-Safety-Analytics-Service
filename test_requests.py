import requests
import json
import io
from PIL import Image

BASE_URL = "http://localhost:8000/api/v1/safety"

def test_evaluate():
    print("Testing /evaluate endpoint...")
    payload = {
        "donation_id": "DON-001",
        "restaurant_name": "El Buen Sabor",
        "description": "Bandeja de arroz con pollo y vegetales",
        "preparation_time": "2023-10-27T12:00:00Z",
        "items": [
            {"name": "Arroz con Pollo", "type": "Plato Principal", "temperature": "65C"},
            {"name": "Ensalada Fresca", "type": "Guarnición", "temperature": "15C"}
        ]
    }
    response = requests.post(f"{BASE_URL}/evaluate", json=payload)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print("-" * 40)

def test_evaluate_image():
    print("Testing /evaluate-image endpoint...")
    
    # Create a dummy image for testing
    image = Image.new('RGB', (100, 100), color = 'green')
    img_byte_arr = io.BytesIO()
    image.save(img_byte_arr, format='JPEG')
    img_byte_arr.seek(0)
    
    metadata = {
        "donation_id": "DON-002",
        "assessment_type": "visual_inspection",
        "container_type": "tupperware_sealed",
        "declared_freshness_hours": "3"
    }
    
    files = {
        "file": ("test_food.jpg", img_byte_arr, "image/jpeg")
    }
    
    data = {
        "metadata": json.dumps(metadata)
    }
    
    response = requests.post(f"{BASE_URL}/evaluate-image", files=files, data=data)
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except Exception:
        print(response.text)
    print("-" * 40)

if __name__ == "__main__":
    test_evaluate()
    test_evaluate_image()
