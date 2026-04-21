"""
Test script to verify /images endpoint works for radiologist user
"""
import requests
import json

# First, login as tr1 (radiologist)
LOGIN_URL = "http://localhost:8000/auth/login"
IMAGES_URL = "http://localhost:8000/images"

login_data = {
    "username": "tr1",
    "password": "tr1"  # Assuming same as username for test user
}

print("Step 1: Logging in as tr1 (radiologist)...")
try:
    response = requests.post(LOGIN_URL, json=login_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    if response.status_code == 200:
        token = response.json().get("token")
        print(f"✓ Got token: {token[:20]}...")
        
        # Step 2: Call /images endpoint with token
        print("\nStep 2: Calling /images endpoint...")
        headers = {"Authorization": f"Bearer {token}"}
        images_response = requests.get(IMAGES_URL, headers=headers)
        
        print(f"Status: {images_response.status_code}")
        images_data = images_response.json()
        print(f"Response type: {type(images_data)}")
        print(f"Number of images: {len(images_data) if isinstance(images_data, list) else 'Not a list'}")
        
        if isinstance(images_data, list):
            print(f"✓ Got {len(images_data)} images")
            if images_data:
                print(f"\nFirst image: {json.dumps(images_data[0], indent=2)}")
        else:
            print(f"Response: {json.dumps(images_data, indent=2)}")
    else:
        print(f"✗ Login failed: {response.json()}")
except Exception as e:
    print(f"✗ Error: {e}")
