#!/usr/bin/env python
"""
Populate database with existing encrypted images
"""
import sqlite3
import os
import json
from datetime import datetime
from pathlib import Path

def register_existing_images():
    """Register encrypted image files in the database"""
    
    conn = sqlite3.connect("storage.db")
    cursor = conn.cursor()
    
    storage_path = Path("secure_storage/watermarked")
    if not storage_path.exists():
        print(f"Storage path not found: {storage_path}")
        return
    
    encrypted_files = list(storage_path.glob("*.enc"))
    print(f"Found {len(encrypted_files)} encrypted image files")
    
    for enc_file in encrypted_files[:5]:  # Register first 5
        image_id = enc_file.stem  # filename without extension
        
        # Skip if already exists
        cursor.execute("SELECT COUNT(*) FROM image_metadata WHERE image_id = ?", (image_id,))
        if cursor.fetchone()[0] > 0:
            print(f"✓ {image_id} already registered")
            continue
        
        # Register in database
        cursor.execute('''
            INSERT INTO image_metadata
            (image_id, filename, original_filename, patient_id, hospital_id,
             upload_date, upload_by, image_type, file_size, original_hash,
             watermarked, encrypted, storage_location, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            image_id,
            f"{image_id}.enc",
            f"{image_id}.jpg",
            "PAT_726f8e83",
            "HOSPITAL_001",
            datetime.now().isoformat(),
            "testdoctor123",  # Upload by test doctor
            "X-RAY",
            enc_file.stat().st_size,
            "hash_placeholder",
            1,  # watermarked
            1,  # encrypted
            str(enc_file),
            json.dumps({"image_type": "X-RAY", "watermark_data": {}})
        ))
        
        print(f"✓ Registered {image_id}")
    
    conn.commit()
    cursor.execute("SELECT COUNT(*) FROM image_metadata")
    total = cursor.fetchone()[0]
    print(f"\nTotal images in database: {total}")
    conn.close()

if __name__ == "__main__":
    register_existing_images()
