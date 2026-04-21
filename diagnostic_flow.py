"""
Diagnostic script that simulates the exact frontend flow
"""
import requests
import json

API_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"

print("="*70)
print("DIAGNOSTIC: Frontend Data Flow Test")
print("="*70)

# Check frontend is running
print("\n1. Checking Frontend Server (Vite)...")
try:
    resp = requests.head(FRONTEND_URL, timeout=2)
    if resp.status_code == 200:
        print("   ✓ Frontend is running on http://localhost:5173")
    else:
        print(f"   ✗ Frontend returned {resp.status_code}")
except Exception as e:
    print(f"   ✗ Frontend not accessible: {e}")

# Check backend is running
print("\n2. Checking Backend API...")
try:
    resp = requests.get(f"{API_URL}/health", timeout=2)
    if resp.status_code == 200:
        print("   ✓ Backend is running on http://localhost:8000")
        data = resp.json()
        print(f"   ✓ Model loaded: {data.get('model_loaded', False)}")
    else:
        print(f"   ✗ Backend returned {resp.status_code}")
except Exception as e:
    print(f"   ✗ Backend not accessible: {e}")

# Test radiologist login
print("\n3. Testing Radiologist Login (tr1)...")
try:
    login_resp = requests.post(
        f"{API_URL}/auth/login",
        json={"username": "tr1", "password": "tr1"},
        timeout=5
    )
    
    if login_resp.status_code == 200:
        login_data = login_resp.json()
        if login_data.get("success"):
            token = login_data.get("token")
            role = login_data.get("role")
            print(f"   ✓ Login successful")
            print(f"   ✓ Role: {role}")
            print(f"   ✓ Token: {token[:20]}...")
        else:
            print(f"   ✗ Login failed: {login_data.get('message')}")
            print("\n   Trying with credentials as provided...")
            # Try getting existing token
            token = None
    else:
        print(f"   ✗ Login request failed with {login_resp.status_code}")
        print(f"   Response: {login_resp.text}")
        token = None
except Exception as e:
    print(f"   ✗ Login failed: {e}")
    token = None

# Test /images endpoint (this is what the frontend calls)
if token:
    print("\n4. Testing /images Endpoint (what DiagnosisPanel calls)...")
    try:
        images_resp = requests.get(
            f"{API_URL}/images",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5
        )
        
        if images_resp.status_code == 200:
            images_data = images_resp.json()
            print(f"   ✓ API call successful")
            print(f"   ✓ Response type: {type(images_data).__name__}")
            
            if isinstance(images_data, list):
                print(f"   ✓ Images returned: {len(images_data)}")
                if len(images_data) > 0:
                    print(f"\n   Sample Image:")
                    img = images_data[0]
                    print(f"     - ID: {img.get('image_id')}")
                    print(f"     - Filename: {img.get('filename')}")
                    print(f"     - Type: {img.get('image_type')}")
                    print(f"     - Date: {img.get('upload_date')}")
                else:
                    print(f"   ✗ No images in response!")
            else:
                print(f"   ✗ Response is not a list: {images_data}")
        else:
            print(f"   ✗ API call failed with {images_resp.status_code}")
            print(f"   Response: {images_resp.text}")
    except Exception as e:
        print(f"   ✗ API call failed: {e}")
else:
    print("\n4. Skipping /images test (no valid token)")

print("\n" + "="*70)
print("SUMMARY:")
print("  - Frontend: http://localhost:5173")
print("  - Backend:  http://localhost:8000")
print("  - Login: tr1 / tr1")
print("  - Check: Navigate to http://localhost:5173 and open 'AI Analysis' tab")
print("="*70)
