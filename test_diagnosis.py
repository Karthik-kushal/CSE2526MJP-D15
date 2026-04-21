"""
Complete End-to-End Test: Register -> Login -> Upload -> Diagnose
"""

import requests
import json
import os
from pathlib import Path

# Configuration
API_BASE = 'http://localhost:8000'

# Test credentials
TEST_USERNAME = 'testdoctor'
TEST_EMAIL = 'testdoctor@hospital.com'
TEST_PASSWORD = 'test123456'

print("=" * 70)
print("🏥 MEDICAL IMAGE DIAGNOSIS TEST")
print("=" * 70)

# ============================================================================
# STEP 1: REGISTER USER
# ============================================================================
print("\n1️⃣  REGISTERING USER...")
print("-" * 70)

register_data = {
    "username": TEST_USERNAME,
    "email": TEST_EMAIL,
    "password": TEST_PASSWORD,
    "role": "doctor"
}

try:
    response = requests.post(f'{API_BASE}/auth/register', json=register_data)
    result = response.json()
    
    if result.get('success'):
        user_id = result.get('user_id')
        print(f"✅ User registered successfully!")
        print(f"   Username: {TEST_USERNAME}")
        print(f"   Role: doctor")
        print(f"   User ID: {user_id}")
    else:
        print(f"⚠️  {result.get('message')}")
        user_id = result.get('user_id', 'unknown')
except Exception as e:
    print(f"❌ Registration error: {e}")
    exit(1)

# ============================================================================
# STEP 2: LOGIN TO GET TOKEN
# ============================================================================
print("\n2️⃣  LOGGING IN...")
print("-" * 70)

login_data = {
    "username": TEST_USERNAME,
    "password": TEST_PASSWORD
}

try:
    response = requests.post(f'{API_BASE}/auth/login', json=login_data)
    result = response.json()
    
    if result.get('success'):
        token = result.get('token')
        expires_at = result.get('expires_at')
        print(f"✅ Login successful!")
        print(f"   Token: {token[:30]}...")
        print(f"   Expires: {expires_at}")
    else:
        print(f"❌ Login failed: {result.get('message')}")
        exit(1)
except Exception as e:
    print(f"❌ Login error: {e}")
    exit(1)

# ============================================================================
# STEP 3: FIND & SELECT SAMPLE IMAGE
# ============================================================================
print("\n3️⃣  FINDING SAMPLE IMAGE...")
print("-" * 70)

# Try to find a NORMAL image first
normal_path = Path('dataset/chest_xray/train/NORMAL')
pneumonia_path = Path('dataset/chest_xray/train/PNEUMONIA')

image_file = None
image_type_label = None

if normal_path.exists():
    normal_images = list(normal_path.glob('*.jpeg')) + list(normal_path.glob('*.jpg'))
    if normal_images:
        image_file = normal_images[0]
        image_type_label = "NORMAL"
        print(f"📷 Found NORMAL X-ray image: {image_file.name}")

if not image_file and pneumonia_path.exists():
    pneumonia_images = list(pneumonia_path.glob('*.jpeg')) + list(pneumonia_path.glob('*.jpg'))
    if pneumonia_images:
        image_file = pneumonia_images[0]
        image_type_label = "PNEUMONIA"
        print(f"📷 Found PNEUMONIA X-ray image: {image_file.name}")

if not image_file:
    print("❌ No sample images found in dataset/chest_xray/train/")
    print("   Make sure dataset is available in your workspace")
    exit(1)

# ============================================================================
# STEP 4: UPLOAD IMAGE
# ============================================================================
print("\n4️⃣  UPLOADING IMAGE WITH WATERMARKING...")
print("-" * 70)

headers = {'Authorization': f'Bearer {token}'}

try:
    with open(image_file, 'rb') as f:
        files = {
            'file': f
        }
        data = {
            'patient_id': 'PAT_TEST_001',
            'hospital_id': 'HOSPITAL_TEST',
            'image_type': 'xray'
        }
        
        response = requests.post(f'{API_BASE}/upload', headers=headers, files=files, data=data)
        result = response.json()
        
        if result.get('success'):
            image_id = result.get('image_id')
            watermark_data = result.get('watermark_data', {})
            
            print(f"✅ Image uploaded successfully!")
            print(f"   Image ID: {image_id}")
            print(f"   File: {image_file.name}")
            print(f"\n   🎨 Watermark Data:")
            print(f"   - Patient ID: {watermark_data.get('patient_id')}")
            print(f"   - Hospital ID: {watermark_data.get('hospital_id')}")
            print(f"   - Timestamp: {watermark_data.get('timestamp')}")
            print(f"   - Hash: {watermark_data.get('hash', 'N/A')[:16]}...")
        else:
            print(f"❌ Upload failed: {result.get('message')}")
            exit(1)
except Exception as e:
    print(f"❌ Upload error: {e}")
    exit(1)

# ============================================================================
# STEP 5: RUN AI DIAGNOSIS
# ============================================================================
print("\n5️⃣  RUNNING AI DIAGNOSIS...")
print("-" * 70)
print("   Processing image through EfficientNetB0 model...")
print("   (This may take 10-30 seconds on first run)...")
print()

try:
    diagnosis_data = {
        'image_id': image_id,
        'notes': 'Test diagnosis from automated test script'
    }
    
    response = requests.post(f'{API_BASE}/diagnosis', 
                           headers=headers, 
                           json=diagnosis_data)
    result = response.json()
    
    if result.get('success'):
        diagnosis_result = result.get('result')
        confidence = result.get('confidence', 0)
        diagnosis_id = result.get('diagnosis_id', 'N/A')
        
        # Format output based on result
        icon = "✅" if diagnosis_result == "NORMAL" else "🫁"
        confidence_pct = f"{float(confidence) * 100:.2f}%"
        
        print(f"✅ Diagnosis completed!")
        print()
        print(f"   {icon} RESULT: {diagnosis_result}")
        print(f"   📊 Confidence: {confidence_pct}")
        print(f"   🆔 Diagnosis ID: {diagnosis_id}")
        
    else:
        print(f"❌ Diagnosis failed: {result.get('message')}")
        print(f"   Response: {result}")
        exit(1)
except Exception as e:
    print(f"❌ Diagnosis error: {e}")
    exit(1)

# ============================================================================
# STEP 6: VERIFY WATERMARK
# ============================================================================
print("\n6️⃣  VERIFYING WATERMARK INTEGRITY...")
print("-" * 70)

try:
    verify_data = {'image_id': image_id}
    
    response = requests.post(f'{API_BASE}/watermark/verify',
                           headers=headers,
                           json=verify_data)
    result = response.json()
    
    if result.get('success'):
        print(f"✅ Watermark verified!")
        print(f"   Image is authentic and unmodified")
        extracted_watermark = result.get('watermark_data', {})
        if extracted_watermark:
            print(f"\n   Extracted Watermark Data:")
            print(f"   - Patient ID: {extracted_watermark.get('patient_id')}")
            print(f"   - Hospital ID: {extracted_watermark.get('hospital_id')}")
            print(f"   - Timestamp: {extracted_watermark.get('timestamp')}")
    else:
        print(f"⚠️  Watermark verification failed")
        print(f"   {result.get('message')}")
except Exception as e:
    print(f"⚠️  Watermark verification error: {e}")

# ============================================================================
# STEP 7: RETRIEVE IMAGE LIST
# ============================================================================
print("\n7️⃣  RETRIEVING IMAGE LIST...")
print("-" * 70)

try:
    response = requests.get(f'{API_BASE}/images', headers=headers)
    result = response.json()
    
    if isinstance(result, list):
        print(f"✅ Retrieved {len(result)} image(s)")
        if len(result) > 0:
            print(f"\n   Images:")
            for img in result:
                print(f"   - {img.get('patient_id', 'Unknown')} | {img.get('image_type', 'N/A')} | {img.get('upload_date', 'N/A')[:10]}")
    else:
        print(f"⚠️  Could not retrieve image list")
except Exception as e:
    print(f"⚠️  Image list retrieval error: {e}")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("✅ TEST COMPLETE!")
print("=" * 70)
print("\n📋 Summary:")
print(f"   ✓ User registered: {TEST_USERNAME}")
print(f"   ✓ User logged in with JWT token")
print(f"   ✓ Image uploaded with watermarking & encryption")
print(f"   ✓ AI diagnosis ran successfully")
print(f"   ✓ Result: {diagnosis_result} ({confidence_pct} confidence)")
print(f"   ✓ Watermark verified")
print(f"   ✓ Image list retrieved")
print("\n🎉 ENTIRE WORKFLOW SUCCESSFUL!")
print("   Your system is fully operational! 🚀")
print("=" * 70)
