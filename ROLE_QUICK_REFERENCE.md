# Role-Based Access Control - Quick Reference

## Visual Role Hierarchy

```
┌─────────────────────────────────────────────────────────┐
│                    SYSTEM ADMIN (🛡️)                     │
│  Full Access | User Management | Audit Logs | All Ops   │
└─────────────────────────────────────────────────────────┘
         ↓                    ↓                   ↓
┌──────────────┐    ┌────────────────┐    ┌──────────────┐
│  DOCTOR (👨) │    │ RADIOLOGIST 🔬 │    │ DATA ACCESS  │
│ Diagnose     │    │ Expert Review  │    │ Management   │
│ Upload       │    │ Analysis       │    │              │
└──────────────┘    └────────────────┘    └──────────────┘
      ↓                      ↓                     ↓
    Images          ✅ All Images            ✅ View All
   Diagnosis        ✅ Expert Docs           ✅ Audit Logs
   Patient Access   ✅ Notes                 ✅ Reports
         
         ↓ (Creates Diagnoses)
         
┌─────────────────────────────────────────────────────────┐
│              PATIENT (👤) - View Own Only                │
│  Own Diagnoses | Own Images | Download Reports          │
└─────────────────────────────────────────────────────────┘
```

---

## Permission Mapping

### Access Control Matrix

```python
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        ✅ VIEW_IMAGE           # View all images
        ✅ UPLOAD_IMAGE         # Upload for any patient
        ✅ RUN_DIAGNOSIS        # Run AI analysis
        ✅ VIEW_DIAGNOSIS       # View all diagnoses
        ✅ MANAGE_USERS         # Create/edit/delete users
        ✅ VIEW_AUDIT_LOG       # Complete audit trail
    ],
    
    UserRole.DOCTOR: [
        ✅ VIEW_IMAGE           # View patient images
        ✅ UPLOAD_IMAGE         # Upload patient images
        ✅ RUN_DIAGNOSIS        # Run AI on uploads
        ✅ VIEW_DIAGNOSIS       # View own diagnoses
        ✅ VIEW_AUDIT_LOG       # Own access logs
        ❌ MANAGE_USERS         # Cannot create users
    ],
    
    UserRole.RADIOLOGIST: [
        ✅ VIEW_IMAGE           # Review all images
        ✅ RUN_DIAGNOSIS        # Specialist analysis
        ✅ VIEW_DIAGNOSIS       # Expert assessment
        ✅ VIEW_AUDIT_LOG       # Activity review
        ❌ UPLOAD_IMAGE         # Cannot upload
        ❌ MANAGE_USERS         # Cannot manage users
    ],
    
    UserRole.PATIENT: [
        ✅ VIEW_IMAGE           # Own images only
        ✅ VIEW_DIAGNOSIS       # Own diagnoses only
        ❌ UPLOAD_IMAGE         # Cannot upload
        ❌ RUN_DIAGNOSIS        # Cannot run diagnosis
        ❌ MANAGE_USERS         # Cannot manage users
        ❌ VIEW_AUDIT_LOG       # No audit access
    ]
}
```

---

## API Endpoint Access by Role

### Authentication Endpoints (ALL ROLES)
```
POST   /auth/login          → Get JWT token
POST   /auth/register       → Create patient account (default)
POST   /auth/verify         → Verify token
POST   /auth/logout         → Logout
```

### Public Endpoints (NO AUTH)
```
GET    /patients            → List for dropdown (public)
GET    /hospitals           → List for dropdown (public)
```

### Patient Endpoints
```
✅ GET    /patient/diagnoses              → Own diagnoses only
✅ GET    /image/{image_id}               → Own images only
✅ GET    /reports/{diagnosis_id}/pdf     → Own reports only
❌ POST   /upload                         → Forbidden
❌ POST   /diagnose                       → Forbidden
```

### Doctor Endpoints
```
✅ POST   /upload                         → Upload patient image
✅ POST   /diagnose                       → Run AI diagnosis
✅ GET    /doctor/diagnoses               → All own diagnoses
✅ GET    /image/{image_id}               → Patient images
✅ GET    /reports                        → All own reports
✅ GET    /audit-log                      → Own access logs
✅ GET    /patients/{patient_id}          → View patient info
✅ GET    /patients                       → List patients
```

### Radiologist Endpoints
```
✅ POST   /diagnose                       → Expert diagnosis
✅ GET    /image/{image_id}               → All images
✅ GET    /doctor/diagnoses               → All diagnoses
✅ GET    /diagnosis/{diagnosis_id}       → Details
✅ GET    /reports                        → All reports
✅ GET    /audit-log                      → Audit trail
❌ POST   /upload                         → Forbidden
❌ POST   /admin/users                    → Forbidden
```

### Admin Endpoints
```
✅ POST   /admin/users                    → Create user
✅ GET    /admin/users                    → List all users
✅ PUT    /admin/users/{user_id}          → Update user
✅ DELETE /admin/users/{user_id}          → Delete user
✅ POST   /admin/users/{user_id}/reset    → Reset password
✅ PUT    /admin/users/{user_id}/role     → Change role
✅ GET    /audit-log                      → Complete logs
✅ GET    /audit-log/export               → Export logs
✅ GET    /admin/stats                    → System stats
✅ ALL OTHER ENDPOINTS                    → Full access
```

---

## Typical Operations by Role

### 👤 PATIENT
```
Login → View Medical Records → See Diagnoses → Download Report
```
**Can do:**
- View own diagnoses
- Download PDF reports
- See confidence scores
- View image details
- Logout

**Cannot do:**
- Upload images
- Run diagnosis
- See other patients' data
- Access system settings

### 👨‍⚕️ DOCTOR
```
Login → Select Patient → Upload Image → Run Diagnosis → Generate Report → Notify Patient
```
**Can do:**
- Upload images for patients
- Run AI diagnosis
- See diagnosis results
- Generate PDF reports
- View all diagnoses they created
- View patient list
- See audit logs
- Download reports

**Cannot do:**
- Create users
- Manage system
- Delete images
- Modify watermarks

### 🔬 RADIOLOGIST
```
Login → View Images → Perform Expert Analysis → Add Notes → Doctor Review
```
**Can do:**
- View all images (read-only)
- Run expert AI analysis
- Add detailed notes
- View all diagnoses
- See complete reports
- Access audit logs
- Review patient context

**Cannot do:**
- Upload images
- Create users
- Delete data
- Modify system

### 🛡️ ADMIN
```
Login → Manage Users → Monitor System → View Audit Logs → Generate Reports
```
**Can do:**
- Create/edit/delete users
- Assign roles
- Reset passwords
- View complete audit trail
- Access all images
- View all diagnoses
- System statistics
- Perform any operation
- Monitor access
- Export audit logs

**Cannot do:**
- Nothing! Full access.

---

## Code Examples

### User Creation by Role

```python
# ADMIN can create users of any role
POST /admin/users
{
    "username": "dr_smith",
    "email": "smith@hospital.com",
    "password": "SecurePassword123!",
    "role": "doctor"  # Can be: patient, doctor, radiologist, admin
}

# PATIENT can self-register (defaults to patient role)
POST /auth/register
{
    "username": "siddharth",
    "email": "siddharth@email.com",
    "password": "SecurePassword123!",
    "role": "patient"  # Only choice for self-registration
}
```

### Doctor Uploading Image

```python
# Doctor selects patient BEFORE uploading
POST /upload
Form Data:
- file: image.jpg
- patient_id: "siddharth"           # Patient's username
- hospital_id: "HOSPITAL_001"       # Selected hospital
- image_type: "xray"                # Image type

Response:
{
    "success": true,
    "message": "Image uploaded and secured",
    "image_id": "abc123def456",
    "watermark_data": {
        "patient_id": "siddharth",
        "hospital_id": "HOSPITAL_001",
        "timestamp": "2026-04-15T10:30:00"
    }
}
```

### Running Diagnosis (Doctor or Radiologist)

```python
# Run AI diagnosis on uploaded image
POST /diagnose
{
    "image_id": "abc123def456",
    "notes": "Suspected pneumonia - urgent review"
}

Response:
{
    "success": true,
    "diagnosis_id": "diag789",
    "result": "PNEUMONIA",
    "confidence": 0.92,
    "report_id": "report456"
}

# Patient can then see this in /patient/diagnoses
```

### Patient Viewing Own Diagnoses

```python
# Patient GET /patient/diagnoses
Response:
{
    "success": true,
    "diagnoses": [
        {
            "diagnosis_id": "diag789",
            "patient_id": "siddharth",
            "diagnosis_result": "PNEUMONIA",
            "confidence": 0.92,
            "performed_at": "2026-04-15T10:30:00",
            "report_id": "report456"
        }
    ]
}

# Patient can download report
GET /reports/diag789/pdf
```

### Admin Managing Users

```python
# List all users
GET /admin/users
Response:
{
    "users": [
        {
            "user_id": "user123",
            "username": "chandana",
            "email": "chandana@hospital.com",
            "role": "doctor",
            "is_active": true
        },
        {
            "user_id": "user456",
            "username": "siddharth",
            "email": "siddharth@email.com",
            "role": "patient",
            "is_active": true
        }
    ]
}

# Change user role
PUT /admin/users/user456/role
{
    "new_role": "doctor"
}

# Deactivate user
DELETE /admin/users/user456
```

---

## Security Features

### 🔐 By Role

**All Roles:**
- JWT authentication required
- SSL/TLS encryption in transit
- Password hashing with salt
- Token expiration

**Patients:**
- Can only access their own data
- Images decrypted only on authorized request
- No access to other patient records

**Doctors:**
- Can see patient data they uploaded
- Watermark prevents tampering
- Audit log of all access
- Cannot modify system

**Radiologists:**
- Read-only expert access
- No upload capability
- Cannot delete data
- Full audit trail

**Admins:**
- Full audit trail
- User activity monitoring
- Can see all access
- Complete logs

---

## Dashboard Visibility by Role

### Patient Dashboard
```
📱 MediScan AI
├─ Header (Logout button)
├─ My Medical Records
│  ├─ Diagnosis List
│  │  ├─ Result (NORMAL/PNEUMONIA)
│  │  ├─ Confidence %
│  │  ├─ Date
│  │  └─ Download Report Button
│  └─ No Records Message
└─ Important Information Box
```

### Doctor Dashboard
```
📱 MediScan AI
├─ Header (Logout)
├─ Image Upload
│  ├─ Patient Selector (dropdown)
│  ├─ Hospital Selector
│  ├─ Image Type
│  └─ Upload Area
├─ My Diagnoses
│  ├─ All diagnoses performed
│  ├─ Patient name
│  ├─ Result & Confidence
│  └─ Reports
└─ Audit Logs
   └─ Access history
```

### Radiologist Dashboard
```
📱 MediScan AI
├─ Header
├─ Image Viewer
│  └─ All system images
├─ AI Analysis Panel
│  ├─ Expert diagnosis
│  └─ Add notes
├─ All Diagnoses
│  └─ System-wide view
└─ Audit Logs
```

### Admin Dashboard
```
📱 MediScan AI
├─ Header
├─ User Management
│  ├─ Create User
│  ├─ Edit User
│  ├─ Change Role
│  ├─ Delete User
│  └─ Reset Password
├─ System Statistics
│  ├─ Total users
│  ├─ Total diagnoses
│  └─ Total images
├─ Audit Log
│  ├─ All activities
│  ├─ User access
│  └─ Export option
└─ System Health
   ├─ Database status
   └─ API health
```

---

## Data Isolation

| Data Type | Patient | Doctor | Radiologist | Admin |
|-----------|---------|--------|-------------|-------|
| Own images | ✅ | ✅ | - | ✅ |
| Own diagnoses | ✅ | ✅ | - | ✅ |
| Patient's images | - | ✅ | ✅ | ✅ |
| All diagnoses | - | ✅ | ✅ | ✅ |
| Audit logs | ❌ | ✅ | ✅ | ✅ |
| User data | ❌ | ❌ | ❌ | ✅ |
| System config | ❌ | ❌ | ❌ | ✅ |

---

## Common Questions

**Q: Can a radiologist upload images?**  
A: No. Radiologists can only view and analyze images uploaded by doctors.

**Q: Can a doctor create another doctor account?**  
A: No. Only admins can create new users and assign roles.

**Q: Can a patient see another patient's diagnoses?**  
A: No. Patients can only see their own diagnoses (filtered by username).

**Q: What can patients do?**  
A: Patients can view their own medical records, diagnoses, and download PDF reports. That's it.

**Q: Can radiologists modify diagnoses?**  
A: No. Radiologists can add expert notes but cannot modify the original AI diagnosis.

**Q: How are images protected?**  
A: Images are watermarked (with patient ID, hospital ID, timestamp), encrypted at rest, and access is logged.

**Q: What happens if someone tries unauthorized access?**  
A: The system rejects the request with 401 (Unauthorized) or 403 (Forbidden) and logs the attempt.

---

## Audit Trail Examples

```
2026-04-15 10:30:00 | chandana (doctor) | UPLOAD_IMAGE | Image uploaded for siddharth
2026-04-15 10:31:00 | chandana (doctor) | RUN_DIAGNOSIS | Diagnosis completed for image abc123
2026-04-15 14:20:00 | siddharth (patient) | VIEW_DIAGNOSIS | Viewed own diagnosis
2026-04-15 14:21:00 | siddharth (patient) | VIEW_IMAGE | Viewed own image
2026-04-15 14:22:00 | siddharth (patient) | DOWNLOAD_REPORT | Downloaded PDF report
2026-04-15 15:00:00 | expert_radiologist (radiologist) | RUN_DIAGNOSIS | Expert analysis completed
2026-04-15 16:00:00 | admin_user (admin) | MANAGE_USERS | Created new doctor: dr_johnson
```

---

## Summary

| Role | Can Upload | Can Diagnose | Can Manage Users | Can View Audit | Best For |
|------|-----------|------------|-----------------|----------------|----------|
| Patient | ❌ | ❌ | ❌ | ❌ | Viewing own records |
| Doctor | ✅ | ✅ | ❌ | ✅ | Clinical workflow |
| Radiologist | ❌ | ✅ | ❌ | ✅ | Expert review |
| Admin | ✅ | ✅ | ✅ | ✅ | System management |
