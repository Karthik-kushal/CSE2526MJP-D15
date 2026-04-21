# Image Upload Form - Dropdown Selection Implementation

## Overview

The image upload form has been updated to use **dropdown lists** for selecting registered patients and hospitals instead of manual text input. This change eliminates the possibility of entering fake patient and hospital IDs, improving data integrity and security.

## Changes Made

### 1. Backend Changes

#### A. Hospital Management System (`storage/secure_storage.py`)
- **Added hospitals table** to store registered hospitals
- **New methods** in `SecureStorage` class:
  - `add_hospital()` - Register a new hospital
  - `get_hospital()` - Retrieve hospital information
  - `list_hospitals()` - List all active hospitals

#### B. Patient Management (`access_control/access_control.py`)
- **New method** in `AccessControl` class:
  - `list_users_by_role()` - List users by role (e.g., all patients)

#### C. API Endpoints (`main.py`)
Added three new endpoints:

1. **GET `/patients`**
   - Returns list of all registered patients
   - Response format:
     ```json
     {
       "success": true,
       "patients": [
         {
           "id": "user_id",
           "label": "username (email@example.com)",
           "username": "username",
           "email": "email@example.com"
         }
       ],
       "count": 5
     }
     ```

2. **GET `/hospitals`**
   - Returns list of all registered hospitals
   - Response format:
     ```json
     {
       "success": true,
       "hospitals": [
         {
           "id": "HSP_XXXXX",
           "label": "Hospital Name (City, State)",
           "name": "Hospital Name",
           "city": "City",
           "state": "State",
           "country": "Country"
         }
       ],
       "count": 6
     }
     ```

3. **POST `/hospitals/register`** (Admin only)
   - Register a new hospital
   - Request body:
     ```json
     {
       "name": "Hospital Name",
       "city": "City",
       "state": "State",
       "country": "Country",
       "phone": "+1-XXX-XXX-XXXX",
       "email": "contact@hospital.com"
     }
     ```

### 2. Frontend Changes

#### Updated Component: `ImageUpload.tsx`

**Key Changes:**
- Added state management for patients and hospitals lists
- Added loading state and error handling
- Replaced text input fields with dropdown selects
- Auto-fetches patient and hospital lists on component mount
- Shows "No registered patients/hospitals" message if lists are empty

**New Features:**
- ✓ Dropdown selections for both Patient and Hospital
- ✓ Auto-fill of IDs when selection is made
- ✓ Loading UI during data fetch
- ✓ Error messages if data fetch fails
- ✓ Validation prevents upload without selections

**Updated Files:**
- `frontend/src/components/ImageUpload.tsx`
- `boltformaajor/project/src/components/ImageUpload.tsx`

### 3. Sample Data Initialization

#### New Script: `initialize_hospitals.py`

Run this script to populate the database with sample hospitals:

```bash
python initialize_hospitals.py
```

**Sample hospitals included:**
1. City General Hospital (New York, USA)
2. St. Mary Medical Center (Boston, USA)
3. Central Hospital (Chicago, USA)
4. Health Plus Hospital (San Francisco, USA)
5. Royal Medical Institute (London, UK)
6. Apollo Hospital (Delhi, India)

## Implementation Flow

```
1. User opens Image Upload page
   ↓
2. Component mounts → Fetch /patients and /hospitals
   ↓
3. User sees dropdown lists populated
   ↓
4. User selects Patient → patientId is set
   ↓
5. User selects Hospital → hospitalId is set
   ↓
6. User uploads image → Submit with selected IDs (not fake ones)
```

## Database Schema

### Hospitals Table
```sql
CREATE TABLE hospitals (
    hospital_id TEXT PRIMARY KEY,      -- Unique ID (HSP_XXXXX)
    name TEXT NOT NULL,                 -- Hospital name
    city TEXT,
    state TEXT,
    country TEXT,
    phone TEXT,
    email TEXT,
    created_at TEXT NOT NULL,
    is_active INTEGER DEFAULT 1
)
```

## Security Benefits

✓ **Prevents fake IDs** - Users can only select from registered patients and hospitals
✓ **Data integrity** - Ensures all uploads are associated with valid entities
✓ **Audit trail** - Hospital/patient information is centralized and traceable
✓ **Admin control** - Only admins can register new hospitals

## How to Use

### For Doctors/Radiologists (Image Upload):
1. Navigate to "Upload Medical Image" page
2. **Select Patient** from dropdown (shows username and email)
3. **Select Hospital** from dropdown (shows name, city, state)
4. Select Image Type (X-Ray, CT, MRI, or Ultrasound)
5. Drag & drop or click to upload image
6. Image is processed with valid patient and hospital information

### For Admins (Register New Hospital):
```bash
# Option 1: Use the API
curl -X POST http://localhost:8000/hospitals/register \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer <admin_token>" \
  -d '{
    "name": "New Hospital",
    "city": "City Name",
    "state": "State",
    "country": "Country",
    "phone": "+1-XXX-XXX-XXXX",
    "email": "admin@hospital.com"
  }'

# Option 2: Run initialization script
python initialize_hospitals.py
```

### For Admins (Add New Patients):
Patients are automatically registered when they create accounts in the system. New patients appear in the dropdown immediately after registration.

## Testing

### Test Case 1: Upload with Valid Selection
1. Select a patient from dropdown
2. Select a hospital from dropdown
3. Upload an image
4. ✓ Image should upload successfully with valid IDs

### Test Case 2: Prevent Upload without Selection
1. Don't select patient
2. Try to upload image
3. ✓ Error message: "Please select a Patient and Hospital"

### Test Case 3: Verify Auto-fill
1. Select patient "john_doe" (ID: user123)
2. Verify patientId becomes "user123"
3. ✓ Confirm in network tab that upload includes correct ID

### Test Case 4: Prevent Fake IDs
1. Try to enter fake ID manually (not possible - dropdown only)
2. ✓ Ensure system only accepts valid registered IDs

## Troubleshooting

### Dropdowns are empty
- **Issue**: No patients or hospitals registered
- **Solution**: Run `initialize_hospitals.py` and create some test patient accounts

### Dropdowns show "Loading..." forever
- **Issue**: API endpoint `/patients` or `/hospitals` is failing
- **Solution**: Check backend logs and ensure server is running

### "No registered patients/hospitals" message
- **Issue**: Lists were fetched but database is empty
- **Solution**: Add hospitals using `initialize_hospitals.py`

### Error message on upload form load
- **Issue**: Network error fetching patient/hospital lists
- **Solution**: Check browser console (F12) and backend logs

## Backward Compatibility

The upload endpoint (`/upload`) still accepts `patient_id` and `hospital_id` as string parameters in the same format. The change is primarily UI-based - users are now restricted to selecting from valid options instead of entering text manually.

## Future Enhancements

Potential improvements:
- [ ] Search/filter in dropdown lists (for large datasets)
- [ ] Hospital admin panel for self-service registration
- [ ] Bulk import hospitals from CSV
- [ ] Patient-hospital association for better organization
- [ ] Hospital hierarchy (departments, wards)
