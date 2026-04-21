"""
Test tr1 login with the correct password
"""
import requests

API_URL = "http://localhost:8000"

print("Testing tr1 login with password: testradiologist1")
login_resp = requests.post(
    f"{API_URL}/auth/login",
    json={"username": "tr1", "password": "testradiologist1"},
    timeout=5
)

login_data = login_resp.json()
print(f"Login success: {login_data.get('success')}")

if login_data.get("success"):
    token = login_data.get("token")
    role = login_data.get("role")
    print(f"✓ Login successful!")
    print(f"✓ Role: {role}")
    print(f"✓ Token: {token[:20]}...")
    
    # Now test /images endpoint
    print(f"\n2. Testing /images endpoint (what DiagnosisPanel calls)...")
    images_resp = requests.get(
        f"{API_URL}/images",
        headers={"Authorization": f"Bearer {token}"},
        timeout=5
    )
    
    images_data = images_resp.json()
    if isinstance(images_data, list):
        print(f"✓ SUCCESS! Got {len(images_data)} images")
        if images_data:
            print(f"\nSample images for dropdown:")
            for i, img in enumerate(images_data[:3]):
                label = f"{img.get('filename')} - {img.get('image_type')} ({img.get('upload_date', '')[:10]})"
                print(f"  {i+1}. {label}")
            if len(images_data) > 3:
                print(f"  ... and {len(images_data) - 3} more")
    else:
        print(f"✗ Response: {images_data}")
else:
    print(f"✗ Login failed: {login_data.get('message')}")
