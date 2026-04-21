# Role-Based Access Control - Implementation Details

## How Permissions Are Enforced

### 1. Permission System Architecture

```python
# Define all possible permissions
class Permission(Enum):
    VIEW_IMAGE = "view_image"           # Can view/decrypt images
    UPLOAD_IMAGE = "upload_image"       # Can upload new images
    RUN_DIAGNOSIS = "run_diagnosis"     # Can run AI model
    VIEW_DIAGNOSIS = "view_diagnosis"   # Can see diagnosis results
    MANAGE_USERS = "manage_users"       # Can create/modify users
    VIEW_AUDIT_LOG = "view_audit_log"   # Can access audit trail

# Define all roles
class UserRole(Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    PATIENT = "patient"
    RADIOLOGIST = "radiologist"

# Map each role to its permissions
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permission.VIEW_IMAGE,
        Permission.UPLOAD_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.MANAGE_USERS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.DOCTOR: [
        Permission.VIEW_IMAGE,
        Permission.UPLOAD_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.RADIOLOGIST: [
        Permission.VIEW_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.PATIENT: [
        Permission.VIEW_IMAGE,
        Permission.VIEW_DIAGNOSIS
    ]
}
```

---

## 2. JWT Authentication Flow

### User Login
```python
@app.post("/auth/login")
async def login(request: UserLoginRequest):
    """
    1. Verify username and password
    2. Create JWT token with user info
    3. Return token to client
    """
    success, message, session_info = access_control.login(
        username=request.username,
        password=request.password
    )
    
    if success:
        return {
            "success": True,
            "token": session_info.get('token'),      # JWT Token
            "user_id": session_info.get('user_id'),
            "username": session_info.get('username'),
            "role": session_info.get('role'),        # User's role
            "expires_at": session_info.get('expires_at')
        }
```

### JWT Token Structure
```
Header: {
    "alg": "HS256",
    "typ": "JWT"
}

Payload: {
    "user_id": "abc123",
    "username": "chandana",
    "role": "doctor",                    # Role is embedded
    "exp": 1723456789,
    "iat": 1623456789
}

Signature: HMACSHA256(header + payload, secret_key)
```

---

## 3. Permission Checking at Each Endpoint

### Step-by-Step Flow

```
Client Request
    ↓
Extract Token from Authorization Header
    ↓
Verify JWT Signature & Expiration
    ↓
Extract User Info (user_id, role)
    ↓
Check if User Has Required Permission
    ↓
If ✅ Allowed: Proceed with operation
If ❌ Denied: Return 403 Forbidden
```

### Example: Upload Image Endpoint

```python
@app.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    patient_id: str = None,
    hospital_id: str = "HOSPITAL_001",
    image_type: str = "xray",
    current_user: Dict = Depends(check_permission(Permission.UPLOAD_IMAGE))
):
    """
    This endpoint requires UPLOAD_IMAGE permission
    
    FastAPI automatically:
    1. Extracts token from Authorization header
    2. Verifies JWT
    3. Gets user info
    4. Checks if user has UPLOAD_IMAGE permission
    5. Only if ✅ proceeds to function
    """
    
    # At this point, we KNOW user is authenticated and authorized
    user_id = current_user.get('user_id')
    user_role = current_user.get('role')
    
    # Who can reach here?
    # ✅ ADMIN (has all permissions)
    # ✅ DOCTOR (has UPLOAD_IMAGE)
    # ❌ RADIOLOGIST (no UPLOAD_IMAGE)
    # ❌ PATIENT (no UPLOAD_IMAGE)
```

---

## 4. Permission Checking Implementation

### The Permission Checker Function

```python
def check_permission(required_permission: Permission):
    """
    Factory function that creates a dependency checker
    
    Usage in endpoint:
        Depends(check_permission(Permission.UPLOAD_IMAGE))
    
    This returns a function that:
    1. Gets the current user's token
    2. Verifies the token
    3. Checks if user has the required permission
    4. Returns user info if authorized, raises 403 if not
    """
    async def permission_checker(
        current_user: Dict = Depends(get_current_user)
    ) -> Dict:
        user_id = current_user.get('user_id')
        
        # Check if user has required permission
        if not access_control.check_permission(user_id, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User does not have {required_permission.value} permission"
            )
        
        return current_user
    
    return permission_checker
```

### The Actual Permission Check

```python
def check_permission(self, user_id: str, required_permission: Permission) -> bool:
    """
    Check if user has a specific permission
    
    Process:
    1. Get user from database
    2. Get user's role
    3. Get permissions for that role
    4. Check if required permission is in that list
    """
    
    # Get user's role from database
    user = self.get_user(user_id)
    if not user or not user['is_active']:
        return False
    
    user_role = UserRole(user['role'])
    
    # Get permissions for this role
    user_permissions = ROLE_PERMISSIONS.get(user_role, [])
    
    # Check if required permission is in the list
    return required_permission in user_permissions
```

---

## 5. Real-World Example: Doctor Uploading Image

### Request Flow

```
1️⃣  CLIENT (Doctor Chandana)
    POST /upload
    Header: Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    Body: {
        "file": <image.jpg>,
        "patient_id": "siddharth",
        "hospital_id": "HOSPITAL_001"
    }

2️⃣  SERVER - Extract Token
    Token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

3️⃣  SERVER - Verify JWT
    ✅ Signature is valid
    ✅ Token not expired
    Decoded payload:
    {
        "user_id": "chandana_123",
        "username": "chandana",
        "role": "doctor"
    }

4️⃣  SERVER - Check Permission
    Required: Permission.UPLOAD_IMAGE
    
    Get user's role: UserRole.DOCTOR
    Get permissions: [
        VIEW_IMAGE,
        UPLOAD_IMAGE,     ← ✅ FOUND!
        RUN_DIAGNOSIS,
        VIEW_DIAGNOSIS,
        VIEW_AUDIT_LOG
    ]
    
    ✅ AUTHORIZED - Proceed

5️⃣  SERVER - Process Request
    1. Validate image file
    2. Create watermark with patient_id="siddharth"
    3. Encrypt image
    4. Store in secure storage
    5. Log operation in audit trail

6️⃣  RESPONSE
    {
        "success": true,
        "image_id": "abc123def456",
        "message": "Image uploaded successfully"
    }
```

---

## 6. Denied Access Example: Radiologist Uploading

### Request Flow

```
1️⃣  CLIENT (Radiologist)
    POST /upload
    Header: Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
    Body: {file, patient_id, ...}

2️⃣  SERVER - Extract & Verify Token
    Decoded:
    {
        "user_id": "radiologist_456",
        "username": "dr_expert",
        "role": "radiologist"
    }

3️⃣  SERVER - Check Permission
    Required: Permission.UPLOAD_IMAGE
    
    Get user's role: UserRole.RADIOLOGIST
    Get permissions: [
        VIEW_IMAGE,
        RUN_DIAGNOSIS,
        VIEW_DIAGNOSIS,
        VIEW_AUDIT_LOG
    ]
    
    ❌ UPLOAD_IMAGE NOT FOUND!

4️⃣  RESPONSE - 403 Forbidden
    HTTP/1.1 403 Forbidden
    {
        "detail": "User does not have upload_image permission"
    }

5️⃣  AUDIT LOG
    2026-04-15 10:30:00 | radiologist_456 | UPLOAD_IMAGE | DENIED
```

---

## 7. Database Permission Storage

### Users Table
```sql
CREATE TABLE users (
    user_id TEXT PRIMARY KEY,
    username TEXT UNIQUE,
    email TEXT UNIQUE,
    password_hash TEXT,
    salt TEXT,
    role TEXT,                    -- 'admin', 'doctor', 'patient', 'radiologist'
    is_active INTEGER DEFAULT 1,
    created_at TEXT,
    last_login TEXT
);

-- Example records:
INSERT INTO users VALUES (
    'chandana_123', 'chandana', 'chandana@hospital.com', 'hash...', 'salt...', 'doctor', 1, '2026-04-01', '2026-04-15'
);

INSERT INTO users VALUES (
    'siddharth_456', 'siddharth', 'siddharth@email.com', 'hash...', 'salt...', 'patient', 1, '2026-04-10', '2026-04-15'
);
```

### When User Logs In
```python
def login(username: str, password: str) -> Tuple[bool, str, Dict]:
    # Get user from database
    cursor.execute('SELECT user_id, username, role FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    
    # Verify password matches
    if not verify_password(password, user['password_hash']):
        return False, "Invalid password", {}
    
    # Create JWT with role embedded
    token = create_jwt_token(
        user_id=user['user_id'],
        username=user['username'],
        role=user['role']           # Role is stored in token
    )
    
    return True, "Login successful", {
        'token': token,
        'user_id': user['user_id'],
        'username': user['username'],
        'role': user['role']
    }
```

---

## 8. Protected Endpoints Summary

### By Permission

#### VIEW_IMAGE
```python
@app.get("/image/{image_id}")
async def get_image(
    image_id: str,
    current_user: Dict = Depends(check_permission(Permission.VIEW_IMAGE))
):
    # ✅ ADMIN, DOCTOR, RADIOLOGIST, PATIENT
    # ❌ None blocked
```

#### UPLOAD_IMAGE
```python
@app.post("/upload")
async def upload_image(
    current_user: Dict = Depends(check_permission(Permission.UPLOAD_IMAGE))
):
    # ✅ ADMIN, DOCTOR
    # ❌ RADIOLOGIST, PATIENT
```

#### RUN_DIAGNOSIS
```python
@app.post("/diagnose")
async def run_diagnosis(
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    # ✅ ADMIN, DOCTOR, RADIOLOGIST
    # ❌ PATIENT
```

#### VIEW_DIAGNOSIS
```python
@app.get("/patient/diagnoses")
async def get_patient_diagnoses(
    current_user: Dict = Depends(check_permission(Permission.VIEW_DIAGNOSIS))
):
    # ✅ ADMIN, DOCTOR, RADIOLOGIST, PATIENT
    # ❌ None blocked
```

#### MANAGE_USERS
```python
@app.post("/admin/users")
async def create_user(
    current_user: Dict = Depends(check_permission(Permission.MANAGE_USERS))
):
    # ✅ ADMIN ONLY
    # ❌ DOCTOR, RADIOLOGIST, PATIENT
```

#### VIEW_AUDIT_LOG
```python
@app.get("/audit-log")
async def get_audit_log(
    current_user: Dict = Depends(check_permission(Permission.VIEW_AUDIT_LOG))
):
    # ✅ ADMIN, DOCTOR, RADIOLOGIST
    # ❌ PATIENT
```

---

## 9. Audit Trail Logging

### Every Operation Is Logged

```python
def log_action(
    user_id: str,
    action: str,
    resource: str,
    status: str = "SUCCESS",
    details: str = ""
):
    """Log all operations for audit trail"""
    
    conn = sqlite3.connect(self.db_path)
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO audit_log (user_id, action, resource, status, details, timestamp)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, action, resource, status, details, datetime.now().isoformat()))
    
    conn.commit()
    conn.close()
```

### Example Audit Trail

```
Timestamp           | User ID         | Action    | Resource | Status  | Details
2026-04-15 10:20   | chandana_123    | LOGIN     | auth     | SUCCESS | Logged in via API
2026-04-15 10:21   | chandana_123    | UPLOAD    | image    | SUCCESS | Uploaded for siddharth
2026-04-15 10:22   | chandana_123    | DIAGNOSE  | image    | SUCCESS | Diagnosis: PNEUMONIA
2026-04-15 10:30   | radiologist_456 | UPLOAD    | image    | DENIED  | No UPLOAD_IMAGE permission
2026-04-15 10:31   | radiologist_456 | DIAGNOSE  | image    | SUCCESS | Expert analysis added
2026-04-15 14:00   | siddharth_456   | LOGIN     | auth     | SUCCESS | Logged in via API
2026-04-15 14:01   | siddharth_456   | VIEW      | diag     | SUCCESS | Viewed own diagnosis
2026-04-15 14:02   | siddharth_456   | DOWNLOAD  | report   | SUCCESS | Downloaded PDF
```

---

## 10. Security Best Practices

### In This System

✅ **Passwords are hashed**
```python
def hash_password(password: str, salt: bytes) -> str:
    """SHA-256 hash with salt"""
    return hashlib.sha256(salt + password.encode()).hexdigest()
```

✅ **JWT tokens expire**
```python
# Token valid for 24 hours
exp_time = datetime.utcnow() + timedelta(hours=24)
```

✅ **All operations logged**
- Who did what
- When they did it
- Result (success/denied)

✅ **Role-based, not user-based**
- Permissions tied to roles, not individuals
- Easy to change permissions: modify role mapping
- Admins can change roles as needed

✅ **Least privilege principle**
- Patients: minimum access (own data only)
- Doctors: clinical access (their uploads)
- Radiologists: review access (all data)
- Admins: full access (system management)

✅ **Defense in depth**
- Token verification
- Permission checking
- Role validation
- Audit logging
- Data encryption

---

## 11. Adding New Role

### If you needed to add a "SUPERVISOR" role:

```python
# 1. Add to UserRole enum
class UserRole(Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    PATIENT = "patient"
    RADIOLOGIST = "radiologist"
    SUPERVISOR = "supervisor"          # ← NEW

# 2. Define permissions for supervisor
ROLE_PERMISSIONS = {
    # ... existing roles ...
    UserRole.SUPERVISOR: [
        Permission.VIEW_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.VIEW_AUDIT_LOG,
        Permission.MANAGE_USERS         # Can manage OTHER users
    ]
}

# 3. Database automatically supports it
# Create user: CREATE ... role='supervisor'

# 4. Permissions automatically applied
# No code changes needed in endpoints!
```

---

## 12. Removing Permission from Role

### If doctors should NOT upload images:

```python
# Change this:
UserRole.DOCTOR: [
    Permission.VIEW_IMAGE,
    Permission.UPLOAD_IMAGE,        # ← REMOVE THIS LINE
    Permission.RUN_DIAGNOSIS,
    Permission.VIEW_DIAGNOSIS,
    Permission.VIEW_AUDIT_LOG
]

# To this:
UserRole.DOCTOR: [
    Permission.VIEW_IMAGE,
    Permission.RUN_DIAGNOSIS,
    Permission.VIEW_DIAGNOSIS,
    Permission.VIEW_AUDIT_LOG
]

# Now all doctor uploads will be rejected with 403 Forbidden
# No endpoint changes needed!
```

---

## Summary

```
┌─ User Logs In
│   └─ JWT Token Created (with role embedded)
│
├─ User Makes API Request
│   └─ Token in Authorization Header
│
├─ Server Receives Request
│   ├─ Verify Token Signature
│   ├─ Check Token Expiration
│   └─ Extract User Info & Role
│
├─ Check Permission
│   ├─ Get user's role
│   ├─ Get permissions for that role
│   └─ Is required permission in list?
│
├─ If ✅ YES
│   ├─ Process request
│   ├─ Log successful action
│   └─ Return result
│
└─ If ❌ NO
    ├─ Return 403 Forbidden
    ├─ Log denied attempt
    └─ Don't process request
```

This architecture makes it:
- **Easy to understand**: Role → Permissions → Endpoints
- **Easy to change**: Modify ROLE_PERMISSIONS dict
- **Easy to audit**: Every action logged
- **Secure**: Multiple layers of validation
- **Flexible**: Can add roles without changing code
