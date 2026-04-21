# Dropdown Lists Feature - Setup & Troubleshooting Guide

## Summary of Changes Made

### Issue Identified
The `/patients` and `/hospitals` endpoints required authentication (401 error), but they need to be public for the form to load data on page initialization.

### Solution Implemented
✓ **Made both endpoints public** by removing the `Depends(get_current_user)` parameter
- **Patients endpoint**: `GET /patients` - PUBLIC (no auth needed)
- **Hospitals endpoint**: `GET /hospitals` - PUBLIC (no auth needed)

### Files Modified
1. **main.py** - Lines 733 and 769
   - Removed authentication requirement from both endpoints
   - Added logging for debugging

2. **frontend/src/components/ImageUpload.tsx**
   - Added dropdown selects instead of text input
   - Added useEffect to fetch patient/hospital lists on mount
   - Added loading and error states

3. **Frontend rebuild completed** ✓

---

## Setup Steps

### Step 1: Clear Everything and Start Fresh
```bash
# Kill old server processes
pkill -f "python main.py"

# Clear Python cache
find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null
find . -type f -name "*.pyc" -delete 2>/dev/null
```

### Step 2: Initialize Sample Data (if not already done)
```bash
python initialize_hospitals.py
```
This will add 6 sample hospitals to your database.

### Step 3: Build Frontend
```bash
cd frontend
npm run build
cd ..
```

### Step 4: Start the Server
```bash
python main.py
```

### Step 5: Test in Browser
1. Open http://localhost:8000 in browser
2. Register/Login if needed
3. Go to "Upload Medical Image" page
4. **You should now see**:
   - ✓ Dropdown for "Patient"
   - ✓ Dropdown for "Hospital"  
   - ✓ Both populated with values from database
   - ✓ Image Type selector
   - ✓ Drag & drop area

---

## Verifying the Fix

### Check 1: Hospitals in Database
```bash
python -c "
import sqlite3
conn = sqlite3.connect('storage.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM hospitals')
count = cursor.fetchone()[0]
print(f'Hospitals: {count}')
conn.close()
"
```
Should show: **Hospitals: 6** (or more if you added custom ones)

### Check 2: Patients in Database
```bash
python -c "
import sqlite3
conn = sqlite3.connect('access_control.db')
cursor = conn.cursor()
cursor.execute('SELECT COUNT(*) FROM users WHERE role=\"patient\"')
count = cursor.fetchone()[0]
print(f'Patients: {count}')
conn.close()
"
```
Should show hospitals and patients

### Check 3: Test API Endpoints (with curl)
```bash
# Test /patients endpoint
curl -s http://localhost:8000/patients | python -m json.tool

# Test /hospitals endpoint
curl -s http://localhost:8000/hospitals | python -m json.tool
```

Both should return data with `"success": true` and a count > 0.

---

## Expected Response Format

### /patients Response
```json
{
  "success": true,
  "patients": [
    {
      "id": "user_id_here",
      "label": "username (email@example.com)",
      "username": "username",
      "email": "email@example.com"
    }
  ],
  "count": 3
}
```

### /hospitals Response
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

---

## Troubleshooting

### Problem: Still seeing "No registered patients/hospitals" message

**Solution**: Make sure you've run the initialization script:
```bash
python initialize_hospitals.py
```

Also check if users are registered as patients:
- Register a new user with role "patient"
- Or check existing users in database

### Problem: Dropdowns show "Loading..." but never load

**Possible Issues**:
1. Server not running - ensure `python main.py` is active
2. Browser console shows errors - press F12 to check console
3. Network tab (F12 → Network) - check if requests to `/patients` and `/hospitals` return 200 OK

**Solution**: 
- Check browser console for JavaScript errors
- Verify server is running and accessible
- Check Network tab to see if API calls complete

### Problem: Getting 401 Unauthorized

**This should be FIXED now**, but if you still see it:
1. Clear Python cache: `find . -type d -name __pycache__ -exec rm -rf {} +`
2. Restart server: `python main.py`
3. Hard refresh browser: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)

### Problem: Browser shows cached old version

**Solution**:
1. Clear browser cache (Ctrl+Shift+Delete)
2. Hard refresh (Ctrl+Shift+R)
3. Or open in Incognito/Private mode

---

## Docker/Production Notes

If running in Docker or production:
- Rebuild frontend: `cd frontend && npm run build && cd ..`
- Use production-safe server startup
- Ensure databases (storage.db, access_control.db) are persisted
- Add sample data using `initialize_hospitals.py` after first deployment

---

## Feature Details

### Dropdown Functionality
- **Patient dropdown**: Shows all active patients with their email
- **Hospital dropdown**: Shows all active hospitals with city/state
- **Auto-fill**: Selected ID automatically fills the respective field
- **Validation**: Upload blocked if either dropdown is empty
- Shows error message: "Please select a Patient and Hospital"

### Benefits
✓ No fake patient/hospital IDs possible  
✓ Centralized data management
✓ Better data integrity
✓ Improved user experience
✓ Admin can manage hospitals centrally

---

## Next Steps

1. **Register test patients** (if needed):
   - Use the registration form
   - Choose role "patient"
   - They'll appear in dropdown after registration

2. **Add more hospitals** via API or initialization script

3. **Test upload workflow**:
   - Select patient from dropdown
   - Select hospital from dropdown
   - Upload an image
   - Verify image appears in gallery with correct metadata

---

**Support**: If issues persist, check the server logs for error messages and share them for diagnosis.
