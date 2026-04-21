#!/usr/bin/env python3
"""
Initialize sample hospitals in the database
Run this script once to populate the hospitals table with sample data
"""

from storage import SecureStorage

def initialize_hospitals():
    """Initialize sample hospitals"""
    
    # Initialize storage
    storage = SecureStorage(storage_path="secure_storage", db_path="storage.db")
    
    # Sample hospitals
    sample_hospitals = [
        {
            'name': 'City General Hospital',
            'city': 'New York',
            'state': 'NY',
            'country': 'USA',
            'phone': '+1-212-555-0100',
            'email': 'admin@citygeneralhosp.com'
        },
        {
            'name': 'St. Mary Medical Center',
            'city': 'Boston',
            'state': 'MA',
            'country': 'USA',
            'phone': '+1-617-555-0200',
            'email': 'info@stmarymedical.com'
        },
        {
            'name': 'Central Hospital',
            'city': 'Chicago',
            'state': 'IL',
            'country': 'USA',
            'phone': '+1-312-555-0300',
            'email': 'contact@centralhospital.org'
        },
        {
            'name': 'Health Plus Hospital',
            'city': 'San Francisco',
            'state': 'CA',
            'country': 'USA',
            'phone': '+1-415-555-0400',
            'email': 'admin@healthplushospital.com'
        },
        {
            'name': 'Royal Medical Institute',
            'city': 'London',
            'state': 'England',
            'country': 'UK',
            'phone': '+44-20-7555-0500',
            'email': 'info@royalmedical.co.uk'
        },
        {
            'name': 'Apollo Hospital',
            'city': 'Delhi',
            'state': 'Delhi',
            'country': 'India',
            'phone': '+91-11-5555-0600',
            'email': 'admin@apollohospital.in'
        }
    ]
    
    print("Initializing sample hospitals...")
    print("-" * 60)
    
    for hospital in sample_hospitals:
        success, message, hospital_id = storage.add_hospital(
            name=hospital['name'],
            city=hospital['city'],
            state=hospital['state'],
            country=hospital['country'],
            phone=hospital['phone'],
            email=hospital['email']
        )
        
        if success:
            print(f"✓ Added: {hospital['name']} (ID: {hospital_id})")
        else:
            print(f"✗ Failed: {hospital['name']} - {message}")
    
    print("-" * 60)
    print("Hospital initialization complete!")
    
    # List all hospitals
    hospitals = storage.list_hospitals(active_only=True)
    print(f"\nTotal hospitals registered: {len(hospitals)}")
    
    for hospital in hospitals:
        print(f"  - {hospital['name']} ({hospital['city']}, {hospital['state']}, {hospital['country']})")


if __name__ == '__main__':
    initialize_hospitals()
