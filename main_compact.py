"""
FastAPI Backend - COMPACT VERSION
Secure Medical Image Diagnosis System
Core: Watermarking + Access Control + Encryption + AI Model
"""

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from pydantic import BaseModel, EmailStr
from typing import Optional
import io
import os
import sqlite3
import numpy as np
from PIL import Image
from datetime import datetime
import logging

# Import custom modules
from watermarking import MedicalImageWatermark
from access_control import AccessControl, UserRole, Permission
from storage import SecureStorage

# Try TensorFlow
try:
    import tensorflow as tf
    model = tf.keras.models.load_model("model/pneumonia_model_best.h5")
    TF_AVAILABLE = True
except:
    TF_AVAILABLE = False
    model = None

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Secure Medical Image Diagnosis API",
    description="AI-powered pneumonia detection with watermarking & AES-128 encryption",
    version="1.0.0"
)

# CORS
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, 
                   allow_methods=["*"], allow_headers=["*"])

# Initialize core modules
watermark_system = MedicalImageWatermark(wavelet='db4', strength=0.5)
access_control = AccessControl(db_path="access_control.db")
secure_storage = SecureStorage(storage_path="secure_storage", db_path="storage.db")

# ============================================================================
# PYDANTIC MODELS
# ============================================================================

class UserRegisterRequest(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: str = "patient"

class UserLoginRequest(BaseModel):
    username: str
    password: str

class DiagnosisRequest(BaseModel):
    image_id: str
    notes: Optional[str] = None

# ============================================================================
# MIDDLEWARE
# ============================================================================

async def get_current_user(authorization: Optional[str] = None) -> dict:
    """Verify JWT token and return user info"""
    try:
        token = authorization.split(" ")[1] if authorization else None
        if not token:
            raise HTTPException(status_code=401, detail="Missing token")
        
        is_valid, user_info = access_control.verify_token(token)
        if not is_valid:
            raise HTTPException(status_code=401, detail="Invalid token")
        
        return user_info
    except:
        raise HTTPException(status_code=401, detail="Auth error")

def check_permission(permission: Permission):
    """Check if user has required permission"""
    async def checker(current_user: dict = Depends(get_current_user)) -> dict:
        if not access_control.check_permission(current_user['user_id'], permission):
            raise HTTPException(status_code=403, detail=f"Missing {permission.value}")
        return current_user
    return checker

# ============================================================================
# AUTH ENDPOINTS
# ============================================================================

@app.post("/auth/register")
async def register(request: UserRegisterRequest):
    """Register new user"""
    try:
        role = UserRole(request.role.lower())
        success, msg, user_id = access_control.register_user(
            request.username, request.email, request.password, role
        )
        
        if success:
            # Auto-login
            login_ok, login_msg, session = access_control.login(
                request.username, request.password
            )
            return {
                "success": True, 
                "token": session.get('token') if login_ok else None,
                "user_id": user_id
            }
        return {"success": False, "message": msg}
    except Exception as e:
        return {"success": False, "message": str(e)}

@app.post("/auth/login")
async def login(request: UserLoginRequest):
    """Login user and return JWT token"""
    try:
        success, msg, session = access_control.login(request.username, request.password)
        
        if success:
            access_control.log_audit(session['user_id'], "LOGIN", f"User logged in")
            return {
                "success": True,
                "token": session.get('token'),
                "user_id": session.get('user_id'),
                "role": session.get('role')
            }
        else:
            access_control.log_audit("UNKNOWN", "LOGIN_FAILED", f"Failed: {request.username}")
            return {"success": False, "message": msg}
    except Exception as e:
        return {"success": False, "message": str(e)}

@app.post("/auth/verify")
async def verify_token(current_user: dict = Depends(get_current_user)):
    """Verify JWT token validity"""
    return {
        "success": True,
        "user_id": current_user.get('user_id'),
        "username": current_user.get('username'),
        "role": current_user.get('role')
    }

# ============================================================================
# IMAGE ENDPOINTS
# ============================================================================

@app.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    patient_id: str = None,
    hospital_id: str = "HOSPITAL_001",
    image_type: str = "xray",
    current_user: dict = Depends(check_permission(Permission.UPLOAD_IMAGE))
):
    """
    Upload medical image
    Process: Watermark → Encrypt → Store
    """
    try:
        user_id = current_user['user_id']
        if not patient_id:
            patient_id = f"PAT_{user_id[:8]}"
        
        # Read file
        contents = await file.read()
        temp_path = f"/tmp/{file.filename}"
        
        with open(temp_path, 'wb') as f:
            f.write(contents)
        
        # Watermark
        watermark_output = f"/tmp/watermarked_{file.filename}"
        success, watermark_data = watermark_system.embed_watermark(
            temp_path, patient_id, hospital_id, watermark_output
        )
        
        if not success:
            return {"success": False, "message": "Watermarking failed"}
        
        # Store encrypted
        success, msg, image_id = secure_storage.store_image(
            watermark_output, patient_id, hospital_id, user_id, 
            image_type, watermark_data
        )
        
        # Cleanup
        os.remove(temp_path)
        os.remove(watermark_output)
        
        if success:
            access_control.log_audit(user_id, "UPLOAD_IMAGE", 
                                   f"Uploaded {image_id} for {patient_id}")
            return {
                "success": True,
                "image_id": image_id,
                "watermark_data": watermark_data
            }
        return {"success": False, "message": msg}
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return {"success": False, "message": str(e)}

@app.get("/image/{image_id}")
async def get_image(
    image_id: str,
    current_user: dict = Depends(check_permission(Permission.VIEW_IMAGE))
):
    """Retrieve and decrypt medical image"""
    try:
        user_id = current_user['user_id']
        
        success, image_data, metadata = secure_storage.retrieve_image(
            image_id, user_id
        )
        
        if not success or not image_data:
            raise HTTPException(status_code=404, detail="Image not found")
        
        access_control.log_audit(user_id, "VIEW_IMAGE", f"Viewed {image_id}")
        
        return StreamingResponse(
            iter([image_data]),
            media_type="image/jpeg",
            headers={"Content-Disposition": f"inline; filename={image_id}.jpg"}
        )
    
    except Exception as e:
        logger.error(f"Retrieve error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# ============================================================================
# DIAGNOSIS ENDPOINT
# ============================================================================

@app.post("/diagnosis")
async def run_diagnosis(
    request: DiagnosisRequest,
    current_user: dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Run AI diagnosis on image
    Process: Retrieve → Verify Watermark → Run Model → Store Result
    """
    try:
        user_id = current_user['user_id']
        
        if not TF_AVAILABLE or model is None:
            return {
                "success": False,
                "message": "AI model not available (TensorFlow not installed)"
            }
        
        # Retrieve image
        success, image_data, metadata = secure_storage.retrieve_image(
            request.image_id, user_id
        )
        
        if not success:
            return {"success": False, "message": "Image not found"}
        
        # Preprocess (224x224)
        image = Image.open(io.BytesIO(image_data)).convert('RGB')
        image_array = np.array(image.resize((224, 224))) / 255.0
        image_array = np.expand_dims(image_array, axis=0)
        
        # Predict
        prediction = model.predict(image_array, verbose=0)[0][0]
        confidence = float(prediction)
        result = "PNEUMONIA" if confidence > 0.5 else "NORMAL"
        confidence_score = confidence if confidence > 0.5 else (1 - confidence)
        
        # Get patient from watermark
        patient_id = metadata.get('watermark_data', {}).get('patient_id', 'UNKNOWN')
        
        # Store diagnosis
        success, msg, diagnosis_id = secure_storage.store_diagnosis(
            request.image_id, patient_id, result, confidence_score,
            "EfficientNetB0_v1.0", user_id, request.notes
        )
        
        if success:
            access_control.log_audit(user_id, "RUN_DIAGNOSIS", 
                                   f"Diagnosed {diagnosis_id}: {result} ({confidence_score:.2%})")
            return {
                "success": True,
                "diagnosis_id": diagnosis_id,
                "result": result,
                "confidence": confidence_score,
                "message": f"{result} ({confidence_score:.2%})"
            }
        
        return {"success": False, "message": msg}
    
    except Exception as e:
        logger.error(f"Diagnosis error: {str(e)}")
        return {"success": False, "message": str(e)}

# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@app.get("/admin/stats")
async def admin_stats(current_user: dict = Depends(get_current_user)):
    """Get system statistics (admin only)"""
    try:
        if current_user['role'] != 'admin':
            raise HTTPException(status_code=403, detail="Admin only")
        
        # Count users
        ac_conn = sqlite3.connect(access_control.db_path)
        ac_cursor = ac_conn.cursor()
        
        ac_cursor.execute("SELECT COUNT(*) FROM users WHERE is_active = 1")
        active_users = ac_cursor.fetchone()[0]
        
        ac_cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'doctor'")
        doctors = ac_cursor.fetchone()[0]
        
        ac_conn.close()
        
        # Count images & diagnoses
        st_conn = sqlite3.connect(secure_storage.db_path)
        st_cursor = st_conn.cursor()
        
        st_cursor.execute("SELECT COUNT(*) FROM image_metadata")
        images = st_cursor.fetchone()[0]
        
        st_cursor.execute("SELECT COUNT(*) FROM diagnosis_records")
        diagnoses = st_cursor.fetchone()[0]
        
        st_conn.close()
        
        return {
            "success": True,
            "active_users": active_users,
            "doctors": doctors,
            "total_images": images,
            "total_diagnoses": diagnoses
        }
    
    except Exception as e:
        return {"success": False, "error": str(e)}

# ============================================================================
# UTILITIES
# ============================================================================

@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model is not None
    }

@app.get("/info")
async def system_info():
    """System info"""
    return {
        "system": "Secure Medical Image Diagnosis API",
        "version": "1.0.0",
        "components": {
            "watermarking": "DWT (db4)",
            "encryption": "AES-128 (Fernet)",
            "auth": "JWT (24h)",
            "model": "EfficientNetB0"
        }
    }

if __name__ == "__main__":
    import uvicorn
    print("\n" + "="*60)
    print("SECURE MEDICAL IMAGE DIAGNOSIS API")
    print("="*60)
    print("API: http://localhost:8000")
    print("Docs: http://localhost:8000/docs")
    print("="*60 + "\n")
    uvicorn.run(app, host="0.0.0.0", port=8000)
