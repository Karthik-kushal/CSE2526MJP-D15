"""
Reset tr1 radiologist account
"""
import sqlite3

# Delete existing tr1 user
print("Resetting tr1 account...")
conn = sqlite3.connect('access_control.db')
cursor = conn.cursor()

# Delete sessions for tr1
cursor.execute("DELETE FROM sessions WHERE user_id IN (SELECT user_id FROM users WHERE username = 'tr1')")

# Delete the user
cursor.execute("DELETE FROM users WHERE username = 'tr1'")

conn.commit()
conn.close()

print("✓ Old tr1 account deleted")
print("\nNow registering new tr1 account...")

# Register new tr1 account
import requests

resp = requests.post(
    "http://localhost:8000/auth/register",
    json={
        "username": "tr1",
        "email": "tr1@hospital.com",
        "password": "Tr1@Password123",
        "role": "radiologist"
    }
)

data = resp.json()
if data.get("success"):
    print(f"✓ New tr1 account created")
    print(f"  Username: tr1")
    print(f"  Password: Tr1@Password123")
    print(f"  Role: radiologist")
else:
    print(f"Error: {data.get('message')}")
