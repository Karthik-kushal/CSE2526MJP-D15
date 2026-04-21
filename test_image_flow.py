#!/usr/bin/env python
"""
Diagnostic script to test image upload and retrieval flow
"""
import requests
import json
import os
from pathlib import Path

BASE_URL = "http://localhost:8000"

def test_flow():
    print("\n" + "="*70)
    print("TESTING IMAGE UPLOAD AND RETRIEVAL FLOW")
    print("="*70)
    
    # Step 1: Register test user
    print("\n[1] Registering test user...")
    register_payload = {
        "username": "testdoctor123",
        "email": "testdoctor@example.com",
        "password": "TestPassword123!",
        "role": "doctor"
    }
    
    response = requests.post(f"{BASE_URL}/auth/register", json=register_payload)
    print(f"    Status: {response.status_code}")
    if response.status_code in [200, 409]:  # 409 = user already exists
        print(f"    Response: {response.json()}")
    else:
        print(f"    Error: {response.text}")
        return
    
    # Step 2: Login
    print("\n[2] Logging in...")
    login_payload = {
        "username": "testdoctor123",
        "password": "TestPassword123!"
    }
    
    response = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    print(f"    Status: {response.status_code}")
    if response.status_code != 200:
        print(f"    Error: {response.text}")
        return
    
    auth_data = response.json()
    token = auth_data.get("token")
    print(f"    Token: {token[:20]}..." if token else "    ERROR: No token received")
    
    if not token:
        return
    
    # Step 3: List my images
    print("\n[3] Listing my images...")
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(f"{BASE_URL}/my-images", headers=headers)
    print(f"    Status: {response.status_code}")
    if response.status_code == 200:
        images = response.json().get("images", [])
        print(f"    Found {len(images)} images")
        if images:
            test_image_id = images[0]['id']
            print(f"    Using image ID: {test_image_id}")
        else:
            print("    No images found. Cannot test image retrieval.")
            return
    else:
        print(f"    Error: {response.text}")
        return
    
    # Step 4: Try to retrieve the image
    print(f"\n[4] Retrieving image {test_image_id}...")
    response = requests.get(f"{BASE_URL}/image/{test_image_id}", headers=headers, timeout=10)
    print(f"    Status: {response.status_code}")
    print(f"    Content-Type: {response.headers.get('content-type')}")
    print(f"    Content-Length: {len(response.content)} bytes")
    
    if response.status_code == 200:
        print(f"    SUCCESS: Image retrieved ({len(response.content)} bytes)")
        # Save to file for inspection
        with open(f"test_image_{test_image_id}.jpg", "wb") as f:
            f.write(response.content)
        print(f"    Saved to: test_image_{test_image_id}.jpg")
    else:
        print(f"    FAILED: {response.text}")
    
    # Step 5: Check database for images
    print("\n[5] Checking database for images...")
    import sqlite3
    conn = sqlite3.connect("storage/storage.db")
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT COUNT(*) FROM image_metadata")
        count = cursor.fetchone()[0]
        print(f"    Total images in DB: {count}")
        
        cursor.execute("SELECT image_id, filename, storage_location FROM image_metadata LIMIT 2")
        for row in cursor.fetchall():
            print(f"    - ID: {row[0]}, File: {row[1]}, Location: {row[2]}")
            
            # Check if file exists
            if os.path.exists(row[2]):
                size = os.path.getsize(row[2])
                print(f"      File exists ({size} bytes)")
            else:
                print(f"      File NOT FOUND at {row[2]}")
    except Exception as e:
        print(f"    Error querying DB: {e}")
    finally:
        conn.close()
    
    print("\n" + "="*70)

if __name__ == "__main__":
    test_flow()
