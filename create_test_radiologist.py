"""
Create a new radiologist test account
"""
import requests

API_URL = "http://localhost:8000"

# Create new radiologist user
new_user = {
    "username": "radiologist_test",
    "email": "rad_test@hospital.com",
    "password": "Password123!",
    "role": "radiologist"
}

print("Creating new radiologist account...")
resp = requests.post(f"{API_URL}/auth/register", json=new_user)
data = resp.json()

if data.get("success"):
    print(f"✓ Account created successfully")
    print(f"  Username: radiologist_test")
    print(f"  Password: Password123!")
    print(f"  Role: radiologist")
    print(f"\nYou can now use these credentials to log in at http://localhost:5173")
else:
    print(f"Error: {data.get('message')}")
