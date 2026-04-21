"""
Create a test radiologist and verify the /images endpoint
"""
import sqlite3
import requests
import json

print("Step 1: Registering a test radiologist user...")
register_url = "http://localhost:8000/auth/register"

test_user = {
    "username": "test_radiologist",
    "email": "test_rad@hospital.com",
    "password": "TestRad123!",
    "role": "radiologist"
}

response = requests.post(register_url, json=test_user)
print(f"Registration Status: {response.status_code}")
print(f"Response: {response.json()}")

if response.status_code in [200, 201]:
    print("✓ User created successfully")
    
    # Step 2: Login
    print("\nStep 2: Logging in...")
    login_url = "http://localhost:8000/auth/login"
    login_data = {
        "username": test_user["username"],
        "password": test_user["password"]
    }
    
    login_response = requests.post(login_url, json=login_data)
    print(f"Login Status: {login_response.status_code}")
    login_result = login_response.json()
    print(f"Response: {login_result}")
    
    if login_result.get("success"):
        token = login_result.get("token")
        print(f"✓ Login successful, token: {token[:20]}...")
        
        # Step 3: Call /images endpoint
        print("\nStep 3: Calling /images endpoint...")
        images_url = "http://localhost:8000/images"
        headers = {"Authorization": f"Bearer {token}"}
        
        images_response = requests.get(images_url, headers=headers)
        print(f"Images Status: {images_response.status_code}")
        images_data = images_response.json()
        
        if isinstance(images_data, list):
            print(f"✓ Success! Got {len(images_data)} images")
            if images_data:
                print(f"\nFirst image preview:")
                print(json.dumps(images_data[0], indent=2))
        else:
            print(f"Response: {json.dumps(images_data, indent=2)}")
    else:
        print(f"✗ Login failed: {login_result.get('message')}")
