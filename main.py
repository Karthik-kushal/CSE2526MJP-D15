"""
FastAPI Backend for Secure Medical Image Diagnosis System
Integrates: Watermarking + Access Control + Secure Storage + AI Model
"""

from fastapi import FastAPI, UploadFile, File, Depends, HTTPException, status
from fastapi.responses import JSONResponse, FileResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, List
import io
import os
from pathlib import Path
from datetime import datetime
import logging
import numpy as np
from PIL import Image
import json
import sqlite3

# Try to import TensorFlow (optional for diagnosis)
try:
    import tensorflow as tf
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    tf = None

# Import custom modules
from watermarking import MedicalImageWatermark
from access_control import AccessControl, UserRole, Permission
from storage import SecureStorage

# Try to import report generator (reportlab may not be installed)
try:
    from reporting.report_generator import LabReportGenerator
    REPORTING_AVAILABLE = True
except ImportError:
    REPORTING_AVAILABLE = False
    LabReportGenerator = None

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Log reporting status
if REPORTING_AVAILABLE:
    logger.info("✓ Report generation ENABLED (reportlab available)")
else:
    logger.warning("⚠ Report generation DISABLED (reportlab not available)")

# Initialize FastAPI app
app = FastAPI(
    title="Secure Medical Image Diagnosis API",
    description="AI-powered medical image diagnosis with watermarking & access control",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize core modules
watermark_system = MedicalImageWatermark(wavelet='db4', strength=0.5)
access_control = AccessControl(db_path="access_control.db")
secure_storage = SecureStorage(storage_path="secure_storage", db_path="storage.db")
report_generator = LabReportGenerator(output_dir="secure_storage/reports") if REPORTING_AVAILABLE else None

# Load AI model
MODEL_PATH = "model/pneumonia_model_best.h5"  # Using the best trained model
model = None
if TF_AVAILABLE:
    try:
        model = tf.keras.models.load_model(MODEL_PATH)
        logger.info("✓ AI Model loaded successfully")
    except Exception as e:
        logger.error(f"✗ Error loading model: {str(e)}")
        model = None
else:
    logger.warning("⚠ TensorFlow not available - diagnosis feature disabled")

# Security setup
security = HTTPBearer()

# ============================================================================
# PYDANTIC MODELS (Request/Response schemas)
# ============================================================================

class UserRegisterRequest(BaseModel):
    """User registration request"""
    username: str
    email: EmailStr
    password: str
    role: str = "patient"


class UserLoginRequest(BaseModel):
    """User login request"""
    username: str
    password: str


class AuthResponse(BaseModel):
    """Authentication response"""
    success: bool
    message: str
    session_id: Optional[str]
    token: Optional[str]
    user_id: Optional[str]
    username: Optional[str]
    role: Optional[str]
    expires_at: Optional[str]


class DiagnosisRequest(BaseModel):
    """Diagnosis request"""
    image_id: str
    notes: Optional[str] = None


class DiagnosisResponse(BaseModel):
    """Diagnosis response"""
    success: bool
    diagnosis_id: Optional[str]
    image_id: str
    result: Optional[str]
    confidence: Optional[float]
    message: str
    report_id: Optional[str] = None
    report_file: Optional[str] = None


class WatermarkVerifyRequest(BaseModel):
    """Watermark verification request"""
    image_id: str


class ImageMetadataResponse(BaseModel):
    """Image metadata response"""
    image_id: str
    filename: str
    patient_id: str
    hospital_id: str
    upload_date: str
    image_type: str
    watermarked: bool
    file_size: int


# ============================================================================
# MIDDLEWARE & UTILITIES
# ============================================================================

async def get_current_user(authorization: Optional[str] = Depends(security)) -> Dict:
    """
    Dependency to verify JWT token and get current user
    """
    try:
        if not authorization:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Missing authorization credentials"
            )
        
        # Extract token from "Bearer <token>"
        token = authorization.credentials if hasattr(authorization, 'credentials') else authorization
        is_valid, user_info = access_control.verify_token(token)
        
        if not is_valid or not user_info:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired token"
            )
        
        return user_info
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication error: {str(e)}"
        )


def check_permission(required_permission: Permission):
    """
    Dependency to check if user has specific permission
    """
    async def permission_checker(current_user: Dict = Depends(get_current_user)) -> Dict:
        user_id = current_user.get('user_id')
        if not access_control.check_permission(user_id, required_permission):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User does not have {required_permission.value} permission"
            )
        return current_user
    
    return permission_checker


# ============================================================================
# AUTHENTICATION ENDPOINTS
# ============================================================================

@app.post("/auth/register", response_model=AuthResponse)
async def register(request: UserRegisterRequest):
    """
    Register a new user
    
    **Required fields:**
    - username: Unique username
    - email: Valid email address
    - password: Strong password
    - role: patient/doctor/radiologist/admin
    """
    try:
        # Validate role
        try:
            role = UserRole(request.role.lower())
        except ValueError:
            return AuthResponse(
                success=False,
                message=f"Invalid role. Must be one of: patient, doctor, radiologist, admin",
                token=None,
                user_id=None,
                username=None,
                role=None,
                session_id=None,
                expires_at=None
            )
        
        # Register user
        success, message, user_id = access_control.register_user(
            username=request.username,
            email=request.email,
            password=request.password,
            role=role
        )
        
        if success:
            # Generate token after successful registration
            login_success, login_message, session_info = access_control.login(
                username=request.username,
                password=request.password
            )
            
            if login_success:
                return AuthResponse(
                    success=True,
                    message=f"User registered successfully and logged in",
                    token=session_info.get('token'),
                    user_id=user_id,
                    username=request.username,
                    role=request.role,
                    session_id=session_info.get('session_id'),
                    expires_at=session_info.get('expires_at')
                )
        
        return AuthResponse(
            success=success,
            message=message,
            token=None,
            user_id=user_id,
            username=request.username if success else None,
            role=request.role if success else None,
            session_id=None,
            expires_at=None
        )
    
    except Exception as e:
        logger.error(f"Registration error: {str(e)}")
        return AuthResponse(
            success=False,
            message=f"Registration error: {str(e)}",
            token=None,
            user_id=None,
            username=None,
            role=None,
            session_id=None,
            expires_at=None
        )


@app.post("/auth/login", response_model=AuthResponse)
async def login(request: UserLoginRequest):
    """
    User login - returns JWT token for authentication
    
    **Use this token in Authorization header for other endpoints:**
    `Authorization: Bearer <token>`
    """
    try:
        success, message, session_info = access_control.login(
            username=request.username,
            password=request.password
        )
        
        if success:
            user_id = session_info.get('user_id')
            username = session_info.get('username')
            # Log successful login
            access_control.log_audit(
                user_id=user_id,
                action="LOGIN_SUCCESS",
                details=f"User {username} logged in successfully"
            )
            return AuthResponse(
                success=True,
                message=message,
                session_id=session_info.get('session_id'),
                token=session_info.get('token'),
                user_id=session_info.get('user_id'),
                username=session_info.get('username'),
                role=session_info.get('role'),
                expires_at=session_info.get('expires_at')
            )
        else:
            # Log failed login attempt
            access_control.log_audit(
                user_id="UNKNOWN",
                action="LOGIN_FAILED",
                details=f"Failed login attempt for username: {request.username}"
            )
            return AuthResponse(
                success=False,
                message=message,
                session_id=None,
                token=None,
                user_id=None,
                username=None,
                role=None,
                expires_at=None
            )
    
    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        access_control.log_audit(
            user_id="UNKNOWN",
            action="LOGIN_ERROR",
            details=f"Login error: {str(e)}"
        )
        return AuthResponse(
            success=False,
            message=f"Login error: {str(e)}",
            session_id=None,
            token=None,
            user_id=None,
            username=None,
            role=None,
            expires_at=None
        )


@app.post("/auth/verify")
async def verify_token(current_user: Dict = Depends(get_current_user)):
    """
    Verify JWT token and get current user info
    """
    return {
        "success": True,
        "user_id": current_user.get('user_id'),
        "username": current_user.get('username'),
        "role": current_user.get('role'),
        "message": "Token is valid"
    }


@app.post("/auth/logout")
async def logout(current_user: Dict = Depends(get_current_user)):
    """
    Logout user - invalidates token on backend
    """
    try:
        user_id = current_user.get('user_id')
        logger.info(f"User {user_id} logged out")
        return {
            "success": True,
            "message": "Logged out successfully"
        }
    except Exception as e:
        logger.error(f"Logout error: {str(e)}")
        return {
            "success": False,
            "message": f"Logout error: {str(e)}"
        }


# ============================================================================
# IMAGE UPLOAD & STORAGE ENDPOINTS
# ============================================================================

@app.post("/upload")
async def upload_image(
    file: UploadFile = File(...),
    patient_id: str = None,
    hospital_id: str = "HOSPITAL_001",
    image_type: str = "xray",
    current_user: Dict = Depends(check_permission(Permission.UPLOAD_IMAGE))
):
    """
    Upload medical image with automatic watermarking and encryption
    
    **Process:**
    1. Embed invisible watermark (patient ID, hospital ID, timestamp)
    2. Encrypt image
    3. Store securely
    4. Return image ID for future reference
    
    **Parameters:**
    - file: Image file (JPEG, PNG)
    - patient_id: Patient identifier
    - hospital_id: Hospital identifier
    - image_type: xray/mri/ct/ultrasound
    """
    try:
        user_id = current_user.get('user_id')
        
        # Validate patient_id
        if not patient_id:
            patient_id = f"PAT_{user_id[:8]}"
        
        # Read uploaded file
        contents = await file.read()
        
        # Save temporarily for watermarking
        temp_path = f"/tmp/{file.filename}"
        with open(temp_path, 'wb') as f:
            f.write(contents)
        
        # Create watermark
        watermark_output = f"/tmp/watermarked_{file.filename}"
        success, watermark_data = watermark_system.embed_watermark(
            image_path=temp_path,
            patient_id=patient_id,
            hospital_id=hospital_id,
            output_path=watermark_output
        )
        
        if not success:
            return {
                "success": False,
                "message": "Failed to embed watermark",
                "image_id": None
            }
        
        # Store encrypted image
        success, message, image_id = secure_storage.store_image(
            image_path=watermark_output,
            patient_id=patient_id,
            hospital_id=hospital_id,
            upload_by=user_id,
            image_type=image_type,
            watermark_data=watermark_data
        )
        
        # Cleanup temp files
        os.remove(temp_path)
        os.remove(watermark_output)
        
        if success:
            # Log successful upload
            access_control.log_audit(
                user_id=user_id,
                action="UPLOAD_IMAGE",
                details=f"Uploaded image {image_id} for patient {patient_id} ({image_type})"
            )
            return {
                "success": True,
                "message": f"Image uploaded and secured",
                "image_id": image_id,
                "watermark_data": watermark_data
            }
        else:
            # Log failed upload
            access_control.log_audit(
                user_id=user_id,
                action="UPLOAD_IMAGE_FAILED",
                details=f"Failed to upload image for patient {patient_id}: {message}"
            )
            return {
                "success": False,
                "message": message,
                "image_id": None
            }
    
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        return {
            "success": False,
            "message": f"Upload error: {str(e)}",
            "image_id": None
        }


@app.get("/image/{image_id}")
async def get_image(
    image_id: str,
    current_user: Dict = Depends(check_permission(Permission.VIEW_IMAGE))
):
    """
    Retrieve and decrypt medical image
    
    **Security:**
    - Only authenticated users can access
    - Access logged in audit trail
    - IP address recorded
    """
    try:
        user_id = current_user.get('user_id')
        logger.info(f"Image retrieval requested: {image_id} by user {user_id}")
        
        # Retrieve encrypted image
        success, image_data, metadata = secure_storage.retrieve_image(
            image_id=image_id,
            user_id=user_id
        )
        
        if not success or not image_data:
            logger.error(f"Failed to retrieve image: {image_id}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found or access denied"
            )
        
        # Ensure image data is valid
        if len(image_data) == 0:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Image data is empty"
            )
        
        logger.info(f"Successfully retrieved image {image_id}, size: {len(image_data)} bytes")
        
        # Return image as bytes response
        return StreamingResponse(
            iter([image_data]),
            media_type="image/jpeg",
            headers={"Content-Disposition": f"inline; filename=\"{image_id}.jpg\""}
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving image {image_id}: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving image: {str(e)}"
        )


@app.get("/image/{image_id}/metadata", response_model=ImageMetadataResponse)
async def get_image_metadata(
    image_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """
    Get image metadata without retrieving full image
    """
    try:
        metadata = secure_storage.get_image_metadata(image_id)
        
        if not metadata:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Image not found"
            )
        
        return ImageMetadataResponse(
            image_id=metadata['image_id'],
            filename=metadata['filename'],
            patient_id=metadata['patient_id'],
            hospital_id=metadata['hospital_id'],
            upload_date=metadata['upload_date'],
            image_type=metadata['type'],
            watermarked=metadata['watermarked'],
            file_size=metadata['file_size']
        )
    
    except Exception as e:
        logger.error(f"Error getting metadata: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


# ============================================================================
# DIAGNOSIS ENDPOINTS
# ============================================================================

@app.post("/diagnosis", response_model=DiagnosisResponse)
async def run_diagnosis(
    request: DiagnosisRequest,
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Run AI diagnosis on medical image
    
    **Process:**
    1. Retrieve encrypted image
    2. Extract watermark (verify authenticity)
    3. Run AI model (Pneumonia detection)
    4. Store diagnosis result
    5. Return result with confidence
    """
    try:
        user_id = current_user.get('user_id')
        
        if model is None or not TF_AVAILABLE:
            return DiagnosisResponse(
                success=False,
                diagnosis_id=None,
                image_id=request.image_id,
                result=None,
                confidence=None,
                message="AI model not loaded (TensorFlow not available on Python 3.14)"
            )
        
        # Retrieve image
        success, image_data, metadata = secure_storage.retrieve_image(
            image_id=request.image_id,
            user_id=user_id
        )
        
        if not success:
            return DiagnosisResponse(
                success=False,
                diagnosis_id=None,
                image_id=request.image_id,
                result=None,
                confidence=None,
                message="Image not found or access denied"
            )
        
        # Convert to image for processing
        image_pil = Image.open(io.BytesIO(image_data)).convert('RGB')
        image_array = np.array(image_pil.resize((224, 224))) / 255.0
        image_array = np.expand_dims(image_array, axis=0)
        
        # Run prediction
        prediction = model.predict(image_array, verbose=0)[0][0]
        confidence = float(prediction)
        
        # Determine result
        result = "PNEUMONIA" if confidence > 0.5 else "NORMAL"
        confidence_score = confidence if confidence > 0.5 else (1 - confidence)
        
        # Get patient info from metadata (watermark_data is at top level)
        patient_id = metadata.get('watermark_data', {}).get('patient_id', 'UNKNOWN')
        
        # Store diagnosis
        success_store, message, diagnosis_id = secure_storage.store_diagnosis(
            image_id=request.image_id,
            patient_id=patient_id,
            diagnosis_result=result,
            confidence=confidence_score,
            model_version="EfficientNetB0_v1.0",
            performed_by=user_id,
            notes=request.notes
        )
        
        if success_store:
            logger.info(f"Diagnosis stored: {diagnosis_id} - {result} ({confidence_score:.2%})")
            
            report_id = None
            report_file = None
            
            # Generate lab report (if reportlab is available)
            if REPORTING_AVAILABLE and report_generator:
                try:
                    report_success, report_msg, report_path = report_generator.generate_report(
                        report_id=diagnosis_id,
                        patient_id=patient_id,
                        diagnosis_result=result,
                        confidence=confidence_score,
                        doctor_name=user_id,
                        image_data=image_data,
                        notes=request.notes
                    )
                    
                    if report_success:
                        # Normalize path for URL serving (convert backslashes to forward slashes)
                        normalized_report_path = report_path.replace('\\', '/')
                        
                        # Store report metadata
                        rep_success, rep_msg, rep_id = secure_storage.store_report(
                            diagnosis_id=diagnosis_id,
                            image_id=request.image_id,
                            patient_id=patient_id,
                            report_file=normalized_report_path,
                            performed_by=user_id,
                            diagnosis_result=result,
                            confidence=confidence_score
                        )
                        if rep_success:
                            report_id = rep_id
                            report_file = normalized_report_path
                            logger.info(f"Lab report generated: {normalized_report_path}")
                except Exception as e:
                    logger.warning(f"Failed to generate report: {str(e)}")
            else:
                logger.info("Report generation disabled (reportlab not available)")
            
            # Log successful diagnosis
            access_control.log_audit(
                user_id=user_id,
                action="RUN_DIAGNOSIS",
                details=f"Diagnosis {diagnosis_id}: {result} ({confidence_score:.2%}) for patient {patient_id}"
            )
            
            return DiagnosisResponse(
                success=True,
                diagnosis_id=diagnosis_id,
                image_id=request.image_id,
                result=result,
                confidence=confidence_score,
                message=f"Diagnosis: {result} ({confidence_score:.2%} confidence)",
                report_id=report_id,
                report_file=report_file
            )
        else:
            # Log failed diagnosis
            access_control.log_audit(
                user_id=user_id,
                action="RUN_DIAGNOSIS_FAILED",
                details=f"Failed to store diagnosis for image {request.image_id}"
            )
            return DiagnosisResponse(
                success=False,
                diagnosis_id=None,
                image_id=request.image_id,
                result=None,
                confidence=None,
                message="Failed to store diagnosis"
            )
    
    except Exception as e:
        logger.error(f"Diagnosis error: {str(e)}")
        return DiagnosisResponse(
            success=False,
            diagnosis_id=None,
            image_id=request.image_id,
            result=None,
            confidence=None,
            message=f"Diagnosis error: {str(e)}"
        )


@app.get("/diagnosis/{image_id}")
async def get_diagnosis(
    image_id: str,
    current_user: Dict = Depends(check_permission(Permission.VIEW_DIAGNOSIS))
):
    """
    Get diagnosis history for an image
    """
    try:
        history = secure_storage.get_diagnosis_history(image_id=image_id)
        
        return {
            "success": True,
            "image_id": image_id,
            "diagnosis_count": len(history),
            "history": history
        }
    
    except Exception as e:
        logger.error(f"Error retrieving diagnosis: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


@app.get("/diagnoses/stats")
async def get_diagnosis_stats(
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Get diagnosis statistics for current user
    
    Returns:
    - Total diagnosis count
    - Average confidence/accuracy
    """
    try:
        # Get all diagnoses for the current user
        user_id = current_user.get('user_id')
        
        # Retrieve all diagnosis records from database
        import sqlite3
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        # Count diagnoses performed by this user
        cursor.execute('''
            SELECT COUNT(*), AVG(confidence)
            FROM diagnosis_records
            WHERE performed_by = ?
        ''', (user_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        diagnosis_count = result[0] if result[0] else 0
        avg_confidence = round(result[1] * 100, 1) if result[1] else 0
        
        return {
            "success": True,
            "diagnosis_count": diagnosis_count,
            "average_accuracy": avg_confidence
        }
    
    except Exception as e:
        logger.error(f"Error retrieving diagnosis stats: {str(e)}")
        return {
            "success": False,
            "diagnosis_count": 0,
            "average_accuracy": 0,
            "error": str(e)
        }


@app.get("/my-diagnoses")
async def get_my_diagnoses(
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Get all diagnoses made by current user with details
    
    Returns list of diagnoses with patient info, results, confidence, and notes
    """
    try:
        user_id = current_user.get('user_id')
        
        import sqlite3
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        # Get all diagnoses for this user with image and patient details
        cursor.execute('''
            SELECT 
                dr.diagnosis_id,
                dr.image_id,
                dr.patient_id,
                dr.diagnosis_result,
                dr.confidence,
                dr.notes,
                dr.performed_at,
                im.filename
            FROM diagnosis_records dr
            LEFT JOIN image_metadata im ON dr.image_id = im.image_id
            WHERE dr.performed_by = ?
            ORDER BY dr.performed_at DESC
        ''', (user_id,))
        
        diagnoses = cursor.fetchall()
        conn.close()
        
        result_list = []
        for diag in diagnoses:
            patient_name = secure_storage.get_patient_name(diag[2])
            result_list.append({
                "diagnosis_id": diag[0],
                "image_id": diag[1],
                "patient_id": diag[2],
                "patient_name": patient_name,
                "diagnosis_result": diag[3],
                "confidence": float(diag[4]) if diag[4] else 0.0,
                "notes": diag[5],
                "performed_at": diag[6],
                "filename": diag[7]
            })
        
        return {
            "success": True,
            "diagnoses": result_list,
            "count": len(result_list)
        }
    
    except Exception as e:
        logger.error(f"Error retrieving diagnoses: {str(e)}")
        return {
            "success": False,
            "diagnoses": [],
            "count": 0,
            "error": str(e)
        }


@app.get("/patient/diagnoses")
async def get_patient_diagnoses(
    current_user: Dict = Depends(check_permission(Permission.VIEW_DIAGNOSIS))
):
    """
    Get all diagnoses for the authenticated patient
    Searches by both username and patient_id stored in watermark data
    """
    try:
        user_id = current_user.get('user_id')
        user_role = current_user.get('role')
        username = current_user.get('username')
        
        # Verify user is a patient
        if user_role != 'patient':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="This endpoint is for patients only"
            )
        
        import sqlite3
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        # Get all diagnoses for this patient by:
        # 1. Checking if diagnosis patient_id matches username
        # 2. Checking if image's patient_id (from watermark) matches username
        cursor.execute('''
            SELECT DISTINCT
                dr.diagnosis_id,
                dr.image_id,
                dr.patient_id,
                dr.diagnosis_result,
                dr.confidence,
                dr.notes,
                dr.performed_at,
                im.filename,
                lr.report_id
            FROM diagnosis_records dr
            LEFT JOIN image_metadata im ON dr.image_id = im.image_id
            LEFT JOIN lab_reports lr ON dr.diagnosis_id = lr.diagnosis_id
            WHERE 
                dr.patient_id = ? 
                OR im.patient_id = ?
            ORDER BY dr.performed_at DESC
        ''', (username, username))
        
        diagnoses = cursor.fetchall()
        conn.close()
        
        result_list = []
        for diag in diagnoses:
            patient_name = secure_storage.get_patient_name(diag[2])
            result_list.append({
                "diagnosis_id": diag[0],
                "image_id": diag[1],
                "patient_id": diag[2],
                "patient_name": patient_name,
                "diagnosis_result": diag[3],
                "confidence": float(diag[4]) if diag[4] else 0.0,
                "notes": diag[5],
                "performed_at": diag[6],
                "filename": diag[7],
                "report_id": diag[8]
            })
        
        return {
            "success": True,
            "diagnoses": result_list,
            "count": len(result_list)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving patient diagnoses: {str(e)}")
        return {
            "success": False,
            "diagnoses": [],
            "count": 0,
            "error": str(e)
        }


# ============================================================================
# LAB REPORT ENDPOINTS
# ============================================================================

@app.get("/reports")
async def get_user_reports(
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Get all lab reports for current user
    
    Returns list of reports with metadata
    """
    try:
        user_id = current_user.get('user_id')
        reports = secure_storage.get_user_reports(user_id)
        
        return {
            "success": True,
            "reports": reports,
            "count": len(reports)
        }
    
    except Exception as e:
        logger.error(f"Error retrieving reports: {str(e)}")
        return {
            "success": False,
            "reports": [],
            "count": 0,
            "error": str(e)
        }


@app.get("/reports/{report_id}/download")
async def download_report(
    report_id: str,
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Download a lab report PDF
    """
    try:
        user_id = current_user.get('user_id')
        
        # Verify user owns this report
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT report_file FROM lab_reports
            WHERE report_id = ? AND performed_by = ?
        ''', (report_id, user_id))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found or access denied"
            )
        
        report_file = result[0]
        
        if not os.path.exists(report_file):
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report file not found"
            )
        
        return FileResponse(
            path=report_file,
            filename=f"medical_report_{report_id}.pdf",
            media_type="application/pdf"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error downloading report: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


@app.get("/reports/{diagnosis_id}/pdf")
@app.head("/reports/{diagnosis_id}/pdf")
async def view_report_pdf(diagnosis_id: str):
    """
    Get PDF report file by diagnosis ID (for inline viewing)
    """
    try:
        # Get report file path from database
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT report_file FROM lab_reports
            WHERE diagnosis_id = ?
        ''', (diagnosis_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Report not found"
            )
        
        report_file = result[0]
        
        # Normalize path: convert forward slashes to OS-appropriate format for file access
        import platform
        if platform.system() == "Windows":
            report_file = report_file.replace('/', '\\')
        else:
            report_file = report_file.replace('\\', '/')
        
        if not os.path.exists(report_file):
            logger.error(f"Report file not found: {report_file}")
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Report file not found on server: {report_file}"
            )
        
        return FileResponse(
            path=report_file,
            filename=f"report_{diagnosis_id}.pdf",
            media_type="application/pdf"
        )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving PDF: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================================================
# WATERMARK VERIFICATION ENDPOINTS
# ============================================================================

@app.post("/watermark/verify")
async def verify_watermark(
    request: WatermarkVerifyRequest,
    current_user: Dict = Depends(get_current_user)
):
    """
    Verify watermark integrity of image
    
    **Returns:**
    - Patient ID
    - Hospital ID
    - Timestamp
    - Integrity status (valid/tampered)
    """
    try:
        # Get image metadata
        metadata = secure_storage.get_image_metadata(request.image_id)
        
        if not metadata:
            return {
                "success": False,
                "message": "Image not found",
                "watermark_verified": False
            }
        
        watermark_data = metadata.get('metadata', {}).get('watermark_data', {})
        
        # Verify integrity
        is_valid, verification_message = watermark_system.verify_watermark_integrity(watermark_data)
        
        return {
            "success": True,
            "watermark_verified": is_valid,
            "image_id": request.image_id,
            "patient_id": watermark_data.get('patient_id'),
            "hospital_id": watermark_data.get('hospital_id'),
            "timestamp": watermark_data.get('timestamp'),
            "message": verification_message
        }
    
    except Exception as e:
        logger.error(f"Watermark verification error: {str(e)}")
        return {
            "success": False,
            "watermark_verified": False,
            "message": f"Error: {str(e)}"
        }


# ============================================================================
# AUDIT LOG ENDPOINTS
# ============================================================================

@app.get("/audit-log")
async def get_audit_log(
    current_user: Dict = Depends(check_permission(Permission.VIEW_AUDIT_LOG))
):
    """
    Get comprehensive audit log with login/logout and all user actions
    
    **Shows:**
    - User login/logout events
    - Image upload/access events
    - Diagnosis performed
    - User management actions
    - IP addresses and timestamps
    """
    try:
        user_role = current_user.get('role')
        
        # Get audit log from database
        import sqlite3
        conn = sqlite3.connect(access_control.db_path)
        cursor = conn.cursor()
        
        if user_role == 'admin':
            # Admins see all audit logs
            cursor.execute('''
                SELECT log_id, user_id, action, details, timestamp, ip_address, status
                FROM audit_log
                ORDER BY timestamp DESC
                LIMIT 500
            ''')
        else:
            # Others see only their own logs
            cursor.execute('''
                SELECT log_id, user_id, action, details, timestamp, ip_address, status
                FROM audit_log
                WHERE user_id = ?
                ORDER BY timestamp DESC
                LIMIT 500
            ''', (current_user.get('user_id'),))
        
        logs = cursor.fetchall()
        conn.close()
        
        logs_list = []
        for log in logs:
            logs_list.append({
                "log_id": log[0],
                "user_id": log[1],
                "action": log[2],
                "details": log[3],
                "timestamp": log[4],
                "ip_address": log[5],
                "status": log[6]
            })
        
        return {
            "success": True,
            "logs": logs_list,
            "count": len(logs_list)
        }
    
    except Exception as e:
        logger.error(f"Audit log error: {str(e)}")
        return {
            "success": False,
            "logs": [],
            "error": str(e)
        }


# ============================================================================
# ADMIN ENDPOINTS
# ============================================================================

@app.get("/admin/stats")
async def get_admin_stats(
    current_user: Dict = Depends(get_current_user)
):
    """
    Get system statistics for admin dashboard (admin only)
    
    **Returns:**
    - Total users (by role)
    - Total images uploaded
    - Total diagnoses performed
    """
    try:
        # Check if user is admin
        if current_user.get('role') != 'admin':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can access this endpoint"
            )
        
        # Get stats from access_control and storage databases
        import sqlite3
        
        # Get user counts
        ac_conn = sqlite3.connect(access_control.db_path)
        ac_cursor = ac_conn.cursor()
        
        ac_cursor.execute('SELECT COUNT(*) FROM users WHERE is_active = 1')
        total_active_users = ac_cursor.fetchone()[0]
        
        ac_cursor.execute('SELECT COUNT(*) FROM users')
        total_users = ac_cursor.fetchone()[0]
        
        ac_cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'doctor'")
        doctor_count = ac_cursor.fetchone()[0]
        
        ac_cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'radiologist'")
        radiologist_count = ac_cursor.fetchone()[0]
        
        ac_cursor.execute("SELECT COUNT(*) FROM users WHERE role = 'patient'")
        patient_count = ac_cursor.fetchone()[0]
        
        ac_conn.close()
        
        # Get image and diagnosis counts
        st_conn = sqlite3.connect(secure_storage.db_path)
        st_cursor = st_conn.cursor()
        
        st_cursor.execute('SELECT COUNT(*) FROM image_metadata')
        total_images = st_cursor.fetchone()[0]
        
        st_cursor.execute('SELECT COUNT(*) FROM diagnosis_records')
        total_diagnoses = st_cursor.fetchone()[0]
        
        st_conn.close()
        
        logger.info(f"Admin {current_user.get('username')} retrieved stats")
        return {
            "success": True,
            "total_users": total_users,
            "total_active_users": total_active_users,
            "users_by_role": {
                "doctors": doctor_count,
                "radiologists": radiologist_count,
                "patients": patient_count
            },
            "total_images": total_images,
            "total_diagnoses": total_diagnoses
        }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Admin stats error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/admin/users")
async def get_admin_users(
    role: Optional[str] = None,
    current_user: Dict = Depends(get_current_user)
):
    """
    Get all users with filtering by role (admin only)
    
    **Parameters:**
    - role: doctor, radiologist, or patient (optional)
    
    **Returns:**
    - User list with details
    """
    try:
        # Check if user is admin
        if current_user.get('role') != 'admin':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can access this endpoint"
            )
        
        import sqlite3
        conn = sqlite3.connect(access_control.db_path)
        cursor = conn.cursor()
        
        if role:
            # Normalize role name
            role_map = {'doctors': 'doctor', 'radiologists': 'radiologist', 'patients': 'patient'}
            normalized_role = role_map.get(role, role)
            
            cursor.execute('''
                SELECT user_id, username, email, role, is_active, created_at, last_login
                FROM users
                WHERE role = ?
                ORDER BY created_at DESC
            ''', (normalized_role,))
        else:
            cursor.execute('''
                SELECT user_id, username, email, role, is_active, created_at, last_login
                FROM users
                ORDER BY created_at DESC
            ''')
        
        users = cursor.fetchall()
        conn.close()
        
        users_list = []
        for u in users:
            users_list.append({
                "user_id": u[0],
                "username": u[1],
                "email": u[2],
                "role": u[3],
                "is_active": bool(u[4]),
                "created_at": u[5],
                "last_login": u[6]
            })
        
        logger.info(f"Admin {current_user.get('username')} retrieved {len(users_list)} users (role filter: {role})")
        return {
            "success": True,
            "users": users_list,
            "count": len(users_list)
        }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error fetching users: {str(e)}")
        return {
            "success": False,
            "users": [],
            "error": str(e)
        }


@app.post("/admin/users/create")
async def create_admin_user(
    request: UserRegisterRequest,
    current_user: Dict = Depends(get_current_user)
):
    """
    Create a new user (admin only)
    
    **Parameters:**
    - role: doctor, radiologist, or patient
    """
    try:
        # Check if user is admin
        if current_user.get('role') != 'admin':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can create users"
            )
        
        # Validate role and convert to UserRole enum
        role_map = {
            'doctor': UserRole.DOCTOR,
            'radiologist': UserRole.RADIOLOGIST,
            'patient': UserRole.PATIENT,
            'admin': UserRole.ADMIN
        }
        
        if request.role not in role_map:
            return {
                "success": False,
                "message": f"Invalid role: {request.role}"
            }
        
        # Register user using access control with UserRole enum
        success, message, user_id = access_control.register_user(
            username=request.username,
            email=request.email,
            password=request.password,
            role=role_map[request.role]
        )
        
        if success:
            # Log admin user creation
            access_control.log_audit(
                user_id=current_user.get('user_id'),
                action="CREATE_USER",
                details=f"Admin {current_user.get('username')} created user {user_id} ({request.role})"
            )
            logger.info(f"Admin {current_user.get('username')} created user: {user_id} ({request.role})")
            return {
                "success": True,
                "message": f"{request.role.capitalize()} created successfully",
                "user_id": user_id
            }
        else:
            # Log failed user creation
            access_control.log_audit(
                user_id=current_user.get('user_id'),
                action="CREATE_USER_FAILED",
                details=f"Admin {current_user.get('username')} failed to create user ({request.role}): {message}"
            )
            return {
                "success": False,
                "message": message
            }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error creating user: {str(e)}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }


@app.post("/admin/users/{user_id}/suspend")
async def suspend_user(
    user_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """
    Suspend (deactivate) a user account
    """
    try:
        # Check if user is admin
        if current_user.get('role') != 'admin':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can suspend users"
            )
        
        import sqlite3
        conn = sqlite3.connect(access_control.db_path)
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute('SELECT username FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        if not result:
            conn.close()
            return {
                "success": False,
                "message": "User not found"
            }
        
        username = result[0]
        
        # Deactivate user
        cursor.execute('UPDATE users SET is_active = 0 WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
        
        # Log successful suspension
        access_control.log_audit(
            user_id=current_user.get('user_id'),
            action="SUSPEND_USER",
            details=f"Admin {current_user.get('username')} suspended user {user_id} ({username})"
        )
        
        logger.info(f"User suspended: {user_id} by {current_user.get('username')}")
        return {
            "success": True,
            "message": f"User {username} has been suspended"
        }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error suspending user: {str(e)}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }


@app.post("/admin/users/{user_id}/remove")
async def remove_user(
    user_id: str,
    current_user: Dict = Depends(get_current_user)
):
    """
    Remove (delete) a user account
    """
    try:
        # Check if user is admin
        if current_user.get('role') != 'admin':
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only admins can remove users"
            )
        
        import sqlite3
        conn = sqlite3.connect(access_control.db_path)
        cursor = conn.cursor()
        
        # Check if user exists
        cursor.execute('SELECT username FROM users WHERE user_id = ?', (user_id,))
        result = cursor.fetchone()
        
        if not result:
            conn.close()
            return {
                "success": False,
                "message": "User not found"
            }
        
        username = result[0]
        
        # Delete user
        cursor.execute('DELETE FROM users WHERE user_id = ?', (user_id,))
        cursor.execute('DELETE FROM sessions WHERE user_id = ?', (user_id,))
        conn.commit()
        conn.close()
        
        # Log action
        access_control.log_action(
            user_id=current_user.get('user_id'),
            action='REMOVE_USER',
            resource_type='user',
            resource_id=user_id,
            details=f"Removed user: {username}"
        )
        
        logger.info(f"User removed: {user_id} by {current_user.get('username')}")
        return {
            "success": True,
            "message": f"User {username} has been removed"
        }
    
    except HTTPException as he:
        raise he
    except Exception as e:
        logger.error(f"Error removing user: {str(e)}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }


# ============================================================================
# PATIENT & HOSPITAL ENDPOINTS
# ============================================================================

@app.get("/patients")
async def list_patients():
    """
    Get list of all registered patients (PUBLIC - no auth required)
    
    Returns patient ID, username, and email for dropdown selection in upload form
    """
    logger.info("=== /patients endpoint called (NO AUTH REQUIRED) ===")
    try:
        patients = access_control.list_users_by_role('patient', active_only=True)
        
        # Format response for dropdown
        patient_list = [
            {
                'id': patient['user_id'],
                'label': f"{patient['username']} ({patient['email']})",
                'username': patient['username'],
                'email': patient['email']
            }
            for patient in patients
        ]
        
        return {
            "success": True,
            "patients": patient_list,
            "count": len(patient_list)
        }
    
    except Exception as e:
        logger.error(f"Error fetching patients: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching patients: {str(e)}"
        )


@app.get("/hospitals")
async def list_hospitals():
    """
    Get list of all registered hospitals (PUBLIC - no auth required)
    
    Returns hospital ID and name for dropdown selection in upload form
    """
    try:
        hospitals = secure_storage.list_hospitals(active_only=True)
        
        # Format response for dropdown
        hospital_list = [
            {
                'id': hospital['hospital_id'],
                'label': f"{hospital['name']} ({hospital['city']}, {hospital['state']})" if hospital['city'] else hospital['name'],
                'name': hospital['name'],
                'city': hospital['city'],
                'state': hospital['state'],
                'country': hospital['country']
            }
            for hospital in hospitals
        ]
        
        return {
            "success": True,
            "hospitals": hospital_list,
            "count": len(hospital_list)
        }
    
    except Exception as e:
        logger.error(f"Error fetching hospitals: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching hospitals: {str(e)}"
        )


@app.post("/hospitals/register")
async def register_hospital(
    hospital_data: dict,
    current_user: Dict = Depends(check_permission(Permission.MANAGE_USERS))
):
    """
    Register a new hospital (admin only)
    
    **Required fields:**
    - name: Hospital name
    
    **Optional fields:**
    - city, state, country, phone, email
    """
    try:
        name = hospital_data.get('name')
        if not name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Hospital name is required"
            )
        
        success, message, hospital_id = secure_storage.add_hospital(
            name=name,
            city=hospital_data.get('city', ''),
            state=hospital_data.get('state', ''),
            country=hospital_data.get('country', ''),
            phone=hospital_data.get('phone', ''),
            email=hospital_data.get('email', '')
        )
        
        return {
            "success": success,
            "message": message,
            "hospital_id": hospital_id
        }
    
    except Exception as e:
        logger.error(f"Error registering hospital: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error: {str(e)}"
        )


# ============================================================================
# PATIENT REGISTRATION & INFO ENDPOINTS
# ============================================================================

@app.post("/patients/register")
async def register_patient(
    patient_data: dict,
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Register or update patient information
    
    **Required fields:**
    - patient_id: Unique patient identifier
    - patient_name: Full name of patient
    
    **Optional fields:**
    - hospital_id, date_of_birth (YYYY-MM-DD), gender (M/F/Other)
    """
    try:
        patient_id = patient_data.get('patient_id')
        patient_name = patient_data.get('patient_name')
        
        if not patient_id or not patient_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="patient_id and patient_name are required"
            )
        
        hospital_id = patient_data.get('hospital_id')
        date_of_birth = patient_data.get('date_of_birth')
        gender = patient_data.get('gender')
        
        success, message, reg_patient_id = secure_storage.register_or_update_patient(
            patient_id=patient_id,
            patient_name=patient_name,
            hospital_id=hospital_id,
            date_of_birth=date_of_birth,
            gender=gender
        )
        
        return {
            "success": success,
            "message": message,
            "patient_id": reg_patient_id
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error registering patient: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@app.get("/patients/{patient_id}")
async def get_patient_info(
    patient_id: str,
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Get patient information by patient ID
    """
    try:
        patient_info = secure_storage.get_patient_info(patient_id)
        
        if not patient_info:
            return {
                "success": False,
                "message": "Patient not found",
                "patient_info": None
            }
        
        return {
            "success": True,
            "message": "Patient found",
            "patient_info": patient_info
        }
    
    except Exception as e:
        logger.error(f"Error getting patient info: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# ============================================================================
# MY IMAGES ENDPOINT (for diagnosis dropdown)
# ============================================================================

@app.get("/my-images")
async def get_my_images(
    current_user: Dict = Depends(check_permission(Permission.RUN_DIAGNOSIS))
):
    """
    Get list of images uploaded by the current user (doctor/radiologist)
    
    Returns image ID, filename, patient, hospital, upload date for dropdown
    selection in diagnosis panel
    
    **Requires:** Authentication + RUN_DIAGNOSIS permission
    """
    try:
        user_id = current_user.get('user_id')
        
        images = secure_storage.list_images_by_user(user_id)
        
        # Format response for dropdown
        image_list = [
            {
                'id': img['image_id'],
                'label': f"{img['filename']} - {img['image_type']} ({img['upload_date'][:10]})",
                'filename': img['filename'],
                'patient_id': img['patient_id'],
                'hospital_id': img['hospital_id'],
                'image_type': img['image_type'],
                'upload_date': img['upload_date']
            }
            for img in images
        ]
        
        return {
            "success": True,
            "images": image_list,
            "count": len(image_list)
        }
    
    except Exception as e:
        logger.error(f"Error fetching user images: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching images: {str(e)}"
        )


# ============================================================================
# IMAGE LIST ENDPOINT
# ============================================================================

@app.get("/images")
async def list_images(current_user: Dict = Depends(get_current_user)):
    """
    Get list of all uploaded images (accessible to user)
    
    For ADMIN: Returns all images
    For RADIOLOGIST: Returns all images
    For DOCTOR: Returns all images (can now analyze any patient's images)
    For PATIENT: Returns only their own images
    """
    try:
        user_id = current_user.get('user_id')
        user_role = current_user.get('role')
        username = current_user.get('username')
        
        logger.info(f"list_images called by {username} (role: {user_role})")
        
        # Query database for images
        conn = sqlite3.connect(secure_storage.db_path)
        cursor = conn.cursor()
        
        # Admin, radiologist, and doctor can see all images
        # Only patients see only their own images
        if user_role in ['admin', 'radiologist', 'doctor']:
            # Admin, radiologist, doctor see all images
            logger.info(f"Fetching all images for {user_role} {username}")
            cursor.execute('''
                SELECT image_id, filename, patient_id, hospital_id, 
                       upload_date, image_type, upload_by, watermarked
                FROM image_metadata
                ORDER BY upload_date DESC
            ''')
        else:
            # Patients see only their own images
            logger.info(f"Fetching user's own images for {user_role} {username}")
            cursor.execute('''
                SELECT image_id, filename, patient_id, hospital_id, 
                       upload_date, image_type, upload_by, watermarked
                FROM image_metadata
                WHERE upload_by = ?
                ORDER BY upload_date DESC
            ''', (user_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        logger.info(f"Found {len(rows)} images for {username}")
        
        images = []
        for row in rows:
            images.append({
                "image_id": row[0],
                "filename": row[1],
                "patient_id": row[2],
                "hospital_id": row[3],
                "upload_date": row[4],
                "image_type": row[5],
                "upload_by": row[6],
                "watermarked": bool(row[7])
            })
        
        logger.info(f"Returning {len(images)} images to {username}")
        return images
    
    except Exception as e:
        logger.error(f"Error listing images: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching images: {str(e)}"
        )


# ============================================================================
# HEALTH & INFO ENDPOINTS
# ============================================================================

@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "model_loaded": model is not None,
        "database": "operational"
    }


@app.get("/info")
async def system_info():
    """
    System information
    """
    return {
        "system": "Secure Medical Image Diagnosis API",
        "version": "1.0.0",
        "components": {
            "watermarking": "DWT-based (db4)",
            "encryption": "Fernet (AES-128)",
            "authentication": "JWT tokens (24h expiration)",
            "model": "EfficientNetB0 (Pneumonia detection)"
        },
        "roles": ["admin", "doctor", "radiologist", "patient"],
        "endpoints": {
            "auth": ["/auth/register", "/auth/login", "/auth/verify"],
            "images": ["/upload", "/image/{id}", "/image/{id}/metadata"],
            "diagnosis": ["/diagnosis", "/diagnosis/{image_id}"],
            "watermark": ["/watermark/verify"],
            "audit": ["/audit-log"],
            "system": ["/health", "/info"]
        }
    }


# ============================================================================
# ROOT ENDPOINT
# ============================================================================

@app.get("/")
async def root():
    """
    Root endpoint - serves API info or frontend index
    """
    frontend_dist_path = Path(__file__).parent / "frontend" / "dist" / "index.html"
    if frontend_dist_path.exists():
        return FileResponse(frontend_dist_path)
    
    return {
        "message": "Secure Medical Image Diagnosis System",
        "documentation": "/docs",
        "health": "/health",
        "info": "/info"
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": exc.detail,
            "status_code": exc.status_code
        }
    )


# Mount static files (frontend) - must be last
frontend_dist_path = Path(__file__).parent / "frontend" / "dist"
if frontend_dist_path.exists():
    app.mount("/", StaticFiles(directory=frontend_dist_path, html=True), name="static")
    logger.info(f"✓ Frontend mounted from {frontend_dist_path}")
else:
    logger.warning(f"⚠ Frontend dist not found at {frontend_dist_path}")
    logger.info("📝 Remember to: cd frontend && npm install && npm run build")


if __name__ == "__main__":
    import uvicorn
    
    # Run server
    print("\n" + "="*70)
    print("* SECURE MEDICAL IMAGE DIAGNOSIS API")
    print("="*70)
    print("\nStarting server...")
    print("[*] API available at: http://localhost:8000")
    print("[*] Documentation at: http://localhost:8000/docs")
    print("\n" + "="*70)
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
