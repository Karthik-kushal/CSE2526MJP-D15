"""
Test & Demo script for Access Control System
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from access_control import AccessControl, UserRole, Permission

print("="*70)
print("ACCESS CONTROL SYSTEM - DEMO")
print("="*70)

# Initialize system
ac = AccessControl(db_path="demo_access_control.db")
print("\n✓ Access control system initialized\n")

# Register users
print("STEP 1: REGISTERING USERS")
print("-" * 70)

users = [
    ("admin_user", "admin@hospital.com", "admin123", UserRole.ADMIN),
    ("dr_smith", "smith@hospital.com", "doctor123", UserRole.DOCTOR),
    ("john_doe", "john@patient.com", "patient123", UserRole.PATIENT),
]

registered_users = {}

for username, email, password, role in users:
    success, message, user_id = ac.register_user(username, email, password, role)
    if success:
        print(f"✓ {username} ({role.value}): {user_id}")
        registered_users[username] = user_id
    else:
        print(f"✗ {username}: {message}")

# Test login
print("\n" + "="*70)
print("STEP 2: USER LOGIN")
print("-" * 70)

success, message, session_info = ac.login("dr_smith", "doctor123", ip_address="192.168.1.1")

if success:
    print(f"✓ {message}")
    print(f"  - User ID: {session_info['user_id']}")
    print(f"  - Role: {session_info['role']}")
    print(f"  - Token: {session_info['token'][:20]}...")
    print(f"  - Expires: {session_info['expires_at']}")
    doctor_token = session_info['token']
else:
    print(f"✗ {message}")

# Test token verification
print("\n" + "="*70)
print("STEP 3: TOKEN VERIFICATION")
print("-" * 70)

is_valid, user_info = ac.verify_token(doctor_token)
if is_valid:
    print(f"✓ Token is valid")
    print(f"  - Username: {user_info['username']}")
    print(f"  - User ID: {user_info['user_id']}")
    print(f"  - Role: {user_info['role']}")
else:
    print(f"✗ Token is invalid")

# Test permission checking
print("\n" + "="*70)
print("STEP 4: PERMISSION CHECKING")
print("-" * 70)

doctor_id = registered_users.get("dr_smith")
permissions_to_check = [
    Permission.VIEW_IMAGE,
    Permission.RUN_DIAGNOSIS,
    Permission.MANAGE_USERS,
]

print(f"\nPermissions for: dr_smith (DOCTOR)")
for perm in permissions_to_check:
    has_perm = ac.check_permission(doctor_id, perm)
    status = "✓" if has_perm else "✗"
    print(f"  {status} {perm.value}")

# Test image access grant
print("\n" + "="*70)
print("STEP 5: IMAGE ACCESS CONTROL")
print("-" * 70)

patient_id = registered_users.get("john_doe")
image_id = "IMG_001234"

success, message = ac.grant_image_access(
    image_id=image_id,
    user_id=patient_id,
    access_type="view",
    granted_by=doctor_id
)

if success:
    print(f"✓ {message}")
    print(f"  - Image: {image_id}")
    print(f"  - User: john_doe ({patient_id})")
    print(f"  - Access Type: view")
else:
    print(f"✗ {message}")

# Test user info retrieval
print("\n" + "="*70)
print("STEP 6: USER INFORMATION")
print("-" * 70)

user_info = ac.get_user_info(doctor_id)
if user_info:
    print(f"✓ User information retrieved:")
    print(f"  - Username: {user_info['username']}")
    print(f"  - Email: {user_info['email']}")
    print(f"  - Role: {user_info['role']}")
    print(f"  - Active: {user_info['is_active']}")
    print(f"  - Created: {user_info['created_at']}")
    print(f"  - Last Login: {user_info['last_login']}")

print("\n" + "="*70)
print("✓ ACCESS CONTROL DEMO COMPLETE")
print("="*70)
print("\nDatabase: demo_access_control.db")
