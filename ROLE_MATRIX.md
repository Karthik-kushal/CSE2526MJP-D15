# Role-Based Access Control - Quick Matrix

## What Each Role Can Do - At a Glance

```
╔═══════════════╦════════════════════════════════════════════════════════════════╗
║    ROLE       ║                      OPERATIONS                               ║
╠═══════════════╬════════════════════════════════════════════════════════════════╣
║               ║                                                                ║
║   👤 PATIENT  ║  ✅ View own diagnoses                                         ║
║               ║  ✅ View own images                                            ║
║  (Minimum)    ║  ✅ Download own reports                                       ║
║               ║  ✅ Logout                                                     ║
║               ║                                                                ║
║  Permissions: ║  VIEW_IMAGE                                                    ║
║    2 of 6     ║  VIEW_DIAGNOSIS                                                ║
║               ║                                                                ║
╠═══════════════╬════════════════════════════════════════════════════════════════╣
║               ║                                                                ║
║👨‍⚕️ DOCTOR   ║  ✅ Upload patient images                                       ║
║               ║  ✅ Select patient before upload                               ║
║ (Clinical)    ║  ✅ Run AI diagnosis                                           ║
║               ║  ✅ View diagnosis results                                     ║
║  Permissions: ║  ✅ Generate PDF reports                                       ║
║    5 of 6     ║  ✅ View all diagnoses they created                            ║
║               ║  ✅ Download reports                                           ║
║               ║  ✅ View audit logs                                            ║
║               ║  ✅ View patient profiles                                      ║
║               ║  ✅ List all patients and hospitals                            ║
║               ║  ❌ Create users                                               ║
║               ║  ❌ Manage system                                              ║
║               ║  ❌ Delete anything                                            ║
║               ║                                                                ║
║ Permissions:  ║  VIEW_IMAGE                                                    ║
║    5 of 6     ║  UPLOAD_IMAGE                                                  ║
║               ║  RUN_DIAGNOSIS                                                 ║
║               ║  VIEW_DIAGNOSIS                                                ║
║               ║  VIEW_AUDIT_LOG                                                ║
║               ║                                                                ║
╠═══════════════╬════════════════════════════════════════════════════════════════╣
║               ║                                                                ║
║🔬 RADIOLOGIST║  ✅ View all system images                                      ║
║               ║  ✅ Perform expert AI analysis                                 ║
║ (Expert       ║  ✅ View all diagnoses                                         ║
║  Review)      ║  ✅ Add expert notes/review                                    ║
║               ║  ✅ View complete audit logs                                   ║
║               ║  ✅ Download reports                                           ║
║               ║  ✅ View patient context                                       ║
║               ║  ❌ Upload images (read-only)                                  ║
║               ║  ❌ Create/manage users                                        ║
║               ║  ❌ Delete or modify data                                      ║
║               ║                                                                ║
║ Permissions:  ║  VIEW_IMAGE                                                    ║
║    4 of 6     ║  RUN_DIAGNOSIS                                                 ║
║               ║  VIEW_DIAGNOSIS                                                ║
║               ║  VIEW_AUDIT_LOG                                                ║
║               ║                                                                ║
╠═══════════════╬════════════════════════════════════════════════════════════════╣
║               ║                                                                ║
║ 🛡️ ADMIN     ║  ✅ Create new users (any role)                                ║
║               ║  ✅ Edit user profiles                                         ║
║ (Full         ║  ✅ Change user roles                                          ║
║  System)      ║  ✅ Delete users                                               ║
║               ║  ✅ Reset user passwords                                       ║
║               ║  ✅ View all users                                             ║
║               ║  ✅ View complete audit trail                                  ║
║               ║  ✅ Export audit logs                                          ║
║               ║  ✅ View system statistics                                     ║
║               ║  ✅ Monitor system health                                      ║
║               ║  ✅ Access ALL endpoints                                       ║
║               ║  ✅ Perform doctor operations                                  ║
║               ║  ✅ Perform radiologist operations                             ║
║               ║                                                                ║
║ Permissions:  ║  ALL 6 PERMISSIONS                                             ║
║    6 of 6     ║                                                                ║
║               ║                                                                ║
╚═══════════════╩════════════════════════════════════════════════════════════════╝
```

---

## Permission Breakdown

### VIEW_IMAGE - View Medical Images
```
Who has it:     ✅ ADMIN  |  ✅ DOCTOR  |  ✅ RADIOLOGIST  |  ✅ PATIENT
Can they:       View images  Yes           Yes              Yes (own only)
Endpoints:      GET /image/{image_id}
```

### UPLOAD_IMAGE - Upload New Images
```
Who has it:     ✅ ADMIN  |  ✅ DOCTOR  |  ❌ RADIOLOGIST  |  ❌ PATIENT
Can they:       Upload      Yes           No               No
Endpoints:      POST /upload
```

### RUN_DIAGNOSIS - Execute AI Analysis
```
Who has it:     ✅ ADMIN  |  ✅ DOCTOR  |  ✅ RADIOLOGIST  |  ❌ PATIENT
Can they:       Diagnose    Yes           Yes              No
Endpoints:      POST /diagnose
```

### VIEW_DIAGNOSIS - See Diagnosis Results
```
Who has it:     ✅ ADMIN  |  ✅ DOCTOR  |  ✅ RADIOLOGIST  |  ✅ PATIENT
Can they:       View diag    Yes           Yes              Yes (own only)
Endpoints:      GET /patient/diagnoses, GET /doctor/diagnoses
```

### MANAGE_USERS - Create/Modify/Delete Users
```
Who has it:     ✅ ADMIN  |  ❌ DOCTOR  |  ❌ RADIOLOGIST  |  ❌ PATIENT
Can they:       Manage      Yes           No               No
Endpoints:      POST /admin/users, PUT /admin/users/*, DELETE /admin/users/*
```

### VIEW_AUDIT_LOG - Access Audit Trail
```
Who has it:     ✅ ADMIN  |  ✅ DOCTOR  |  ✅ RADIOLOGIST  |  ❌ PATIENT
Can they:       Audit       Yes           Yes              No
Endpoints:      GET /audit-log, GET /audit-log/export
```

---

## Common Tasks by Role

### 👤 PATIENT wants to:

| Task | Can Do? | How |
|------|---------|-----|
| See their own diagnoses | ✅ | GET /patient/diagnoses |
| Download report | ✅ | GET /reports/{diagnosis_id}/pdf |
| View their images | ✅ | GET /image/{image_id} |
| See someone else's diagnosis | ❌ | Access Denied (403) |
| Upload an image | ❌ | Forbidden |
| Run AI diagnosis | ❌ | Forbidden |

### 👨‍⚕️ DOCTOR wants to:

| Task | Can Do? | How |
|------|---------|-----|
| Upload image for Siddharth | ✅ | POST /upload (patient_id=siddharth) |
| Run AI diagnosis | ✅ | POST /diagnose |
| See diagnosis they created | ✅ | GET /doctor/diagnoses |
| Create new user account | ❌ | Forbidden |
| Delete user | ❌ | Forbidden |
| See system audit | ✅ | GET /audit-log |

### 🔬 RADIOLOGIST wants to:

| Task | Can Do? | How |
|------|---------|-----|
| View all images | ✅ | GET /image/{image_id} |
| Perform expert analysis | ✅ | POST /diagnose |
| Review all diagnoses | ✅ | GET /doctor/diagnoses |
| Upload image | ❌ | Forbidden |
| Create user | ❌ | Forbidden |
| See audit trail | ✅ | GET /audit-log |

### 🛡️ ADMIN wants to:

| Task | Can Do? | How |
|------|---------|-----|
| Create new doctor | ✅ | POST /admin/users (role=doctor) |
| Change user's role | ✅ | PUT /admin/users/{id}/role |
| Reset password | ✅ | POST /admin/users/{id}/reset-password |
| Delete user | ✅ | DELETE /admin/users/{id} |
| See all audit logs | ✅ | GET /audit-log |
| View system stats | ✅ | GET /admin/stats |
| Do anything else | ✅ | Full access |

---

## Access Control Matrix - Detailed

```
ENDPOINT                        | ADMIN | DOCTOR | RADIOLOGIST | PATIENT
════════════════════════════════╤═══════╤════════╤═════════════╤═════════
Authentication (No Auth Required)
POST   /auth/login              │  ✅   │   ✅   │      ✅     │   ✅
POST   /auth/register           │  ✅   │   ✅   │      ✅     │   ✅
POST   /auth/verify             │  ✅   │   ✅   │      ✅     │   ✅
POST   /auth/logout             │  ✅   │   ✅   │      ✅     │   ✅
────────────────────────────────┼───────┼────────┼─────────────┼─────────
Image Operations
POST   /upload                  │  ✅   │   ✅   │      ❌     │   ❌
GET    /image/{image_id}        │  ✅   │   ✅   │      ✅     │  ✅*
────────────────────────────────┼───────┼────────┼─────────────┼─────────
AI Diagnosis
POST   /diagnose                │  ✅   │   ✅   │      ✅     │   ❌
GET    /patient/diagnoses       │  ✅   │   ✅   │      ✅     │  ✅*
GET    /doctor/diagnoses        │  ✅   │   ✅   │      ✅     │   ❌
GET    /diagnosis/{id}          │  ✅   │   ✅   │      ✅     │   ❌
────────────────────────────────┼───────┼────────┼─────────────┼─────────
Reports
GET    /reports                 │  ✅   │   ✅   │      ✅     │   ❌
GET    /reports/{id}/pdf        │  ✅   │   ✅   │      ✅     │  ✅*
GET    /reports/{id}/download   │  ✅   │   ✅   │      ✅     │  ✅*
────────────────────────────────┼───────┼────────┼─────────────┼─────────
User Management
POST   /admin/users             │  ✅   │   ❌   │      ❌     │   ❌
GET    /admin/users             │  ✅   │   ❌   │      ❌     │   ❌
PUT    /admin/users/{id}        │  ✅   │   ❌   │      ❌     │   ❌
DELETE /admin/users/{id}        │  ✅   │   ❌   │      ❌     │   ❌
────────────────────────────────┼───────┼────────┼─────────────┼─────────
Audit & System
GET    /audit-log               │  ✅   │   ✅   │      ✅     │   ❌
GET    /audit-log/export        │  ✅   │   ✅   │      ✅     │   ❌
GET    /admin/stats             │  ✅   │   ❌   │      ❌     │   ❌
────────────────────────────────┼───────┼────────┼─────────────┼─────────
Patients & Hospitals (Public)
GET    /patients                │  ✅   │   ✅   │      ✅     │   ✅
GET    /hospitals               │  ✅   │   ✅   │      ✅     │   ✅

* Can only access own data
```

---

## Data Visibility Rules

```
DATA TYPE          | ADMIN    | DOCTOR           | RADIOLOGIST    | PATIENT
═══════════════════╤══════════╤══════════════════╤════════════════╤═════════════
All Images         │ ✅ All   │ ✅ Uploaded by   │ ✅ All for     │ ❌ None
                   │          │    self only     │    review      │
───────────────────┼──────────┼──────────────────┼────────────────┼─────────────
All Diagnoses      │ ✅ All   │ ✅ Performed by  │ ✅ All for     │ ❌ None
                   │          │    self only     │    review      │
───────────────────┼──────────┼──────────────────┼────────────────┼─────────────
Patient Records    │ ✅ All   │ ✅ For patients  │ ✅ For         │ ✅ Own only
                   │          │    they worked   │    review      │
                   │          │    with          │                │
───────────────────┼──────────┼──────────────────┼────────────────┼─────────────
Audit Logs         │ ✅ All   │ ✅ Own access    │ ✅ All for     │ ❌ None
                   │          │                  │    review      │
───────────────────┼──────────┼──────────────────┼────────────────┼─────────────
User Data          │ ✅ All   │ ❌ None          │ ❌ None        │ ❌ None
                   │          │                  │                │
───────────────────┼──────────┼──────────────────┼────────────────┼─────────────
System Config      │ ✅ All   │ ❌ None          │ ❌ None        │ ❌ None
```

---

## Response Examples

### ✅ When Authorized (200 OK)
```json
{
    "success": true,
    "data": {...}
}
```

### ❌ When Unauthorized (401 Unauthorized)
```json
{
    "detail": "Missing authorization credentials"
}
```

### ❌ When Forbidden (403 Forbidden)
```json
{
    "detail": "User does not have upload_image permission"
}
```

---

## Quick Decision Tree

### "Can this user do X?"

```
START
  ↓
Does endpoint exist?
  ├─ NO  → 404 Not Found
  │
  └─ YES → Is user authenticated?
      ├─ NO  → 401 Unauthorized
      │
      └─ YES → Get user's role
          └─ Get permissions for role
              └─ Is required permission in list?
                  ├─ NO  → 403 Forbidden
                  │
                  └─ YES → Additional checks:
                      ├─ Patients accessing own data? ✅
                      └─ Others? ✅
                          └─ ALLOW - Process request
```

---

## Cheat Sheet

### Patient
- Can do: ✅ View own medical records
- Cannot do: ❌ Everything else

### Doctor  
- Can do: ✅ Upload images, Run diagnosis, View results
- Cannot do: ❌ Manage users, Delete anything

### Radiologist
- Can do: ✅ View all images, Analyze, Add notes
- Cannot do: ❌ Upload images, Create users

### Admin
- Can do: ✅ Everything
- Cannot do: ❌ Nothing

---

## Common Questions

**Q: Can a radiologist upload an image?**
A: No. ❌ They don't have UPLOAD_IMAGE permission.

**Q: Can a doctor create a patient account?**
A: No. ❌ They don't have MANAGE_USERS permission. Only ADMIN can.

**Q: Can a patient see another patient's diagnosis?**
A: No. ❌ Data is isolated by patient. Patients only see their own data.

**Q: Can a doctor see diagnoses from other doctors?**
A: No. ❌ Doctors only see diagnoses they personally created.

**Q: Can an admin do everything?**
A: Yes. ✅ ADMIN has all 6 permissions. They can do anything in the system.

**Q: How does the system know I'm a doctor?**
A: Your role is embedded in your JWT token. When you login, the token contains your role. Every request checks this token.

**Q: What happens if my token expires?**
A: You get 401 Unauthorized. You need to login again to get a new token.

**Q: Can I change my own role?**
A: No. ❌ Only ADMIN can change roles. Even if you're an admin, you typically need another admin to change your role.

---

## Permissions at a Glance

```
Permission          | Admin | Doctor | Radiologist | Patient
════════════════════╤═══════╤════════╤═════════════╤═════════
VIEW_IMAGE          │  ✅   │   ✅   │      ✅     │   ✅
UPLOAD_IMAGE        │  ✅   │   ✅   │      ❌     │   ❌
RUN_DIAGNOSIS       │  ✅   │   ✅   │      ✅     │   ❌
VIEW_DIAGNOSIS      │  ✅   │   ✅   │      ✅     │   ✅
MANAGE_USERS        │  ✅   │   ❌   │      ❌     │   ❌
VIEW_AUDIT_LOG      │  ✅   │   ✅   │      ✅     │   ❌
════════════════════╧═══════╧════════╧═════════════╧═════════
Count               │   6   │   5    │      4      │   2
```

---

## Files for Reference

📄 **ROLE_PERMISSIONS.md** - Complete detailed guide  
📄 **ROLE_QUICK_REFERENCE.md** - Examples and code  
📄 **ROLE_IMPLEMENTATION.md** - How it works internally  
📄 **ROLE_MATRIX.md** - This file (quick lookup)
