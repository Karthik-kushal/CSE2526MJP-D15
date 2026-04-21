# MediScan AI - Role-Based Access Control

## System Roles & Permissions

This document details what each user role can do in the MediScan AI system.

---

## 1. PATIENT 👤

### Overview
Patients can view their own medical records and diagnoses. They have read-only access to their personal data.

### Permissions
✅ `VIEW_IMAGE` - View their own medical images  
✅ `VIEW_DIAGNOSIS` - View their own diagnosis history and reports  

### Operations

| Operation | Endpoint | Method | Description |
|-----------|----------|--------|-------------|
| View My Medical Records | `/patient/diagnoses` | GET | Retrieve all diagnoses for authenticated patient |
| View My Images | `/image/{image_id}` | GET | View decrypted medical image (own images only) |
| Download Report | `/reports/{diagnosis_id}/pdf` | GET | Download PDF report of diagnosis |
| View Report PDF | `/reports/{diagnosis_id}/pdf` | GET | View diagnosis report inline |

### What They CANNOT Do
❌ Upload images  
❌ Run AI diagnosis  
❌ Access other patients' records  
❌ Manage users  
❌ View audit logs  

### Dashboard Features
- Medical Records page showing all diagnoses
- Diagnosis details (result, confidence, date)
- Download PDF reports
- View diagnosis confidence scores
- Logout button

---

## 2. DOCTOR 👨‍⚕️

### Overview
Doctors can upload patient images, run AI diagnoses, and view patient records. They have full clinical access for diagnosis workflow.

### Permissions
✅ `VIEW_IMAGE` - View patient images  
✅ `UPLOAD_IMAGE` - Upload patient medical images  
✅ `RUN_DIAGNOSIS` - Execute AI diagnosis on images  
✅ `VIEW_DIAGNOSIS` - View diagnosis results  
✅ `VIEW_AUDIT_LOG` - View system audit logs  

### Operations

| Operation | Endpoint | Method | Description |
|-----------|----------|--------|-------------|
| Upload Image | `/upload` | POST | Upload & watermark medical image for patient |
| Run AI Diagnosis | `/diagnose` | POST | Execute AI model on uploaded image |
| Get My Diagnoses | `/doctor/diagnoses` | GET | View all diagnoses performed by this doctor |
| View Image | `/image/{image_id}` | GET | Retrieve patient image for review |
| View Diagnosis | `/diagnosis/{diagnosis_id}` | GET | Get detailed diagnosis result |
| Download Report | `/reports/{report_id}/download` | GET | Download generated lab report |
| View All Reports | `/reports` | GET | List all reports created by doctor |
| View Audit Log | `/audit-log` | GET | Access system audit trail |
| Get Patient Profile | `/patients/{patient_id}` | GET | View patient demographics |
| List All Patients | `/patients` | GET | Get list of registered patients |
| List Hospitals | `/hospitals` | GET | Get list of hospital systems |

### What They CANNOT Do
❌ Upload images without selecting a patient  
❌ Access patients they didn't upload for  
❌ Manage user accounts  
❌ Create radiologist or admin accounts  
❌ Modify watermarks  

### Dashboard Features
- Image upload with patient selection
- AI diagnosis interface
- Diagnosis history for all patients they diagnosed
- Report generation and download
- Patient list and selection
- Hospital and image type selection

---

## 3. RADIOLOGIST 🔬

### Overview
Radiologists are expert reviewers. They can view images, perform specialized AI analysis, and view diagnoses but CANNOT upload images. They focus on analysis and validation.

### Permissions
✅ `VIEW_IMAGE` - View all medical images  
✅ `RUN_DIAGNOSIS` - Execute AI diagnosis (specialized analysis)  
✅ `VIEW_DIAGNOSIS` - View all diagnoses  
✅ `VIEW_AUDIT_LOG` - View system audit logs  

### Operations

| Operation | Endpoint | Method | Description |
|-----------|----------|--------|-------------|
| View Image | `/image/{image_id}` | GET | Review medical image |
| Run Specialized Diagnosis | `/diagnose` | POST | Perform expert AI analysis |
| View All Diagnoses | `/doctor/diagnoses` | GET | Access all diagnoses in system |
| View Specific Diagnosis | `/diagnosis/{diagnosis_id}` | GET | Get detailed diagnosis with expert notes |
| View Audit Log | `/audit-log` | GET | Review system activities |
| Get Patient Profile | `/patients/{patient_id}` | GET | View patient information for context |
| View Reports | `/reports` | GET | Access all generated reports |

### What They CANNOT Do
❌ Upload images  
❌ Manage users  
❌ Create audit logs  
❌ Access administrative functions  
❌ Modify system settings  

### Dashboard Features
- Image viewer for all uploaded images
- Expert diagnosis interface
- Ability to add detailed notes to diagnoses
- Audit log review
- Read-only access to all diagnoses
- No upload or user management sections

---

## 4. ADMIN 🛡️

### Overview
Administrators have full system access. They manage users, system configuration, and have complete audit capabilities.

### Permissions
✅ `VIEW_IMAGE` - View all images  
✅ `UPLOAD_IMAGE` - Upload images  
✅ `RUN_DIAGNOSIS` - Execute diagnoses  
✅ `VIEW_DIAGNOSIS` - View all diagnoses  
✅ `MANAGE_USERS` - Create/modify/delete users  
✅ `VIEW_AUDIT_LOG` - View all audit logs  

### Operations

| Operation | Endpoint | Method | Description |
|-----------|----------|--------|-------------|
| **User Management** |
| Create User | `/admin/users` | POST | Create new user (any role) |
| List All Users | `/admin/users` | GET | View all registered users |
| Get User Details | `/admin/users/{user_id}` | GET | Access user profile |
| Update User | `/admin/users/{user_id}` | PUT | Modify user information |
| Deactivate User | `/admin/users/{user_id}` | DELETE | Remove user access |
| Reset Password | `/admin/users/{user_id}/reset-password` | POST | Reset user password |
| Change User Role | `/admin/users/{user_id}/role` | PUT | Modify user role |
| **Image Management** |
| View All Images | `/image/{image_id}` | GET | Access any patient image |
| Get Image Metadata | `/image/{image_id}/metadata` | GET | View image details |
| **Diagnosis Management** |
| View All Diagnoses | `/doctor/diagnoses` | GET | Access all system diagnoses |
| View Specific Diagnosis | `/diagnosis/{diagnosis_id}` | GET | Get diagnosis details |
| Run Diagnosis | `/diagnose` | POST | Execute AI diagnosis |
| **System Audit** |
| View Audit Log | `/audit-log` | GET | Complete system audit trail |
| Export Audit Log | `/audit-log/export` | GET | Download audit data |
| View Access History | `/audit-log/access` | GET | Access/login history |
| **Reporting** |
| View All Reports | `/reports` | GET | Access all lab reports |
| Download Reports | `/reports/{report_id}/download` | GET | Download any report |
| **System Status** |
| System Health | `/admin/health` | GET | Monitor system status |
| Database Stats | `/admin/stats` | GET | View system statistics |

### What They Can Always Do
✅ Access everything  
✅ Modify any user or system setting  
✅ View complete audit trail  
✅ Perform all operations  
✅ Manage access control  

### Dashboard Features
- User management interface
- Create/edit/delete users
- Role assignment
- System statistics dashboard
- Complete audit log access
- User activity monitoring
- Diagnosis management console
- All doctor and radiologist features
- System configuration panel

---

## Permission Summary Table

| Permission | Admin | Doctor | Radiologist | Patient |
|-----------|-------|--------|------------|---------|
| `VIEW_IMAGE` | ✅ | ✅ | ✅ | ✅ |
| `UPLOAD_IMAGE` | ✅ | ✅ | ❌ | ❌ |
| `RUN_DIAGNOSIS` | ✅ | ✅ | ✅ | ❌ |
| `VIEW_DIAGNOSIS` | ✅ | ✅ | ✅ | ✅ |
| `MANAGE_USERS` | ✅ | ❌ | ❌ | ❌ |
| `VIEW_AUDIT_LOG` | ✅ | ✅ | ✅ | ❌ |

---

## Key Features by Role

### 🔐 Data Privacy & Security
- **Patients**: Can ONLY see their own diagnoses
- **Doctors**: Can see diagnoses they created + audit trail
- **Radiologists**: Can see all diagnoses (for expert review)
- **Admins**: Can see everything (full audit trail)

### 🖼️ Image Access
- **Patients**: Own images only
- **Doctors**: Patient images they uploaded
- **Radiologists**: All images (for specialist review)
- **Admins**: All images (system management)

### 📊 Diagnosis Workflow
1. **Doctor** uploads image → selects patient → runs diagnosis
2. **AI Model** performs analysis
3. **Radiologist** can review the diagnosis (optional)
4. **Patient** can access their diagnosis report
5. **Admin** can audit the entire workflow

### 🔄 Typical Workflows

#### Patient Journey
Patient (logs in) → View Medical Records → See diagnoses from their doctor → Download report

#### Doctor Workflow  
Doctor (logs in) → Dashboard → Select Patient → Upload Image → Run AI Diagnosis → View Results → Generate Report → Patient receives notification

#### Radiologist Review
Radiologist (logs in) → View All Images → Perform Expert Analysis → Add Notes → Doctor notified of expert opinion

#### Admin Management
Admin (logs in) → User Management → Create doctor/radiologist → Monitor audit logs → System maintenance

---

## Special Notes

### Patient-Centric Design
- Patients see diagnoses indexed by their username, not user_id
- Images are decrypted on-demand for authorized viewing
- All patient data is encrypted at rest

### Audit Trail
- All operations are logged with timestamp, user, and action
- Admins can view complete audit trail
- Doctors/Radiologists can see access logs

### Watermarking & Integrity
- All images automatically watermarked with:
  - Patient ID
  - Hospital ID
  - Timestamp
  - Doctor ID who uploaded
- Tamper detection available

### Report Generation
- Doctors can generate PDF reports
- Reports include AI diagnosis + doctor notes
- Patients can download their own reports
- Reports are encrypted in storage

---

## API Authentication

All endpoints (except `/patients` and `/hospitals` dropdowns) require:
```
Authorization: Bearer {JWT_TOKEN}
```

Tokens obtained at login:
- POST `/auth/login` → Returns JWT token
- POST `/auth/register` → Returns JWT token + creates user

Token verification at each protected endpoint checks user role and required permission.

---

## Role Assignment Rules

- **Patients**: Self-registered (registration endpoint allows "patient" role)
- **Doctors**: Created by Admin only
- **Radiologists**: Created by Admin only
- **Admins**: Database initialization only

Only admins can assign or change roles after user creation.
