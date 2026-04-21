"""
Test with the test_radiologist user we created
"""
import requests

API_URL = "http://localhost:8000"

print("Testing with test_radiologist user...")
login_resp = requests.post(
    f"{API_URL}/auth/login",
    json={"username": "test_radiologist", "password": "TestRad123!"},
    timeout=5
)

login_data = login_resp.json()
print(f"Login: {login_data.get('success')}")

if login_data.get("success"):
    token = login_data.get("token")
    role = login_data.get("role")
    print(f"Role: {role}")
    print(f"Token: {token[:20]}...")
    
    # Now test /images endpoint
    print(f"\nTesting /images endpoint...")
    images_resp = requests.get(
        f"{API_URL}/images",
        headers={"Authorization": f"Bearer {token}"},
        timeout=5
    )
    
    images_data = images_resp.json()
    if isinstance(images_data, list):
        print(f"✓ SUCCESS! Got {len(images_data)} images")
        if images_data:
            img = images_data[0]
            print(f"\nFirst image:")
            print(f"  ID: {img.get('image_id')}")
            print(f"  Label: {img.get('filename')} - {img.get('image_type')}")
    else:
        print(f"Response: {images_data}")
else:
    print(f"Login failed: {login_data.get('message')}")
