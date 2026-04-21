"""
Secure Storage Module for Medical Images
Handles encrypted storage, metadata management, and access logging
"""

import os
import sqlite3
import shutil
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional, List, Tuple
from cryptography.fernet import Fernet
import logging
import secrets

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SecureStorage:
    """
    Secure storage system for medical images
    Handles encryption, metadata, and audit trails
    """
    
    def __init__(self, storage_path: str = "secure_storage", db_path: str = "storage.db"):
        """
        Initialize secure storage
        
        Args:
            storage_path (str): Path to storage directory
            db_path (str): Path to SQLite database
        """
        self.storage_path = Path(storage_path)
        self.db_path = db_path
        self.storage_path.mkdir(exist_ok=True)
        
        # Create subdirectories
        (self.storage_path / "original").mkdir(exist_ok=True)
        (self.storage_path / "watermarked").mkdir(exist_ok=True)
        (self.storage_path / "archive").mkdir(exist_ok=True)
        
        # Initialize encryption key
        self.key = self._load_or_create_key()
        self.cipher = Fernet(self.key)
        
        self.init_database()
    
    
    def _load_or_create_key(self) -> bytes:
        """
        Load encryption key from file or create new one
        
        Returns:
            bytes: Encryption key
        """
        key_file = self.storage_path / ".key"
        
        if key_file.exists():
            with open(key_file, 'rb') as f:
                return f.read()
        else:
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            logger.info("New encryption key created")
            return key
    
    
    def init_database(self):
        """Initialize database for metadata and audit trail"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Hospitals table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS hospitals (
                hospital_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                city TEXT,
                state TEXT,
                country TEXT,
                phone TEXT,
                email TEXT,
                created_at TEXT NOT NULL,
                is_active INTEGER DEFAULT 1
            )
        ''')
        
        # Patients table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                patient_id TEXT PRIMARY KEY,
                patient_name TEXT NOT NULL,
                date_of_birth TEXT,
                gender TEXT,
                hospital_id TEXT,
                created_at TEXT NOT NULL,
                FOREIGN KEY (hospital_id) REFERENCES hospitals(hospital_id)
            )
        ''')
        
        # Image metadata table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS image_metadata (
                image_id TEXT PRIMARY KEY,
                filename TEXT NOT NULL,
                original_filename TEXT,
                patient_id TEXT,
                hospital_id TEXT,
                upload_date TEXT NOT NULL,
                upload_by TEXT,
                image_type TEXT,
                file_size INTEGER,
                original_hash TEXT,
                watermark_hash TEXT,
                watermarked INTEGER DEFAULT 0,
                encrypted INTEGER DEFAULT 1,
                storage_location TEXT,
                metadata_json TEXT
            )
        ''')
        
        # Access audit table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS access_audit (
                audit_id TEXT PRIMARY KEY,
                image_id TEXT NOT NULL,
                user_id TEXT,
                action TEXT,
                access_type TEXT,
                timestamp TEXT NOT NULL,
                ip_address TEXT,
                success INTEGER,
                details TEXT,
                FOREIGN KEY (image_id) REFERENCES image_metadata(image_id)
            )
        ''')
        
        # Diagnosis records table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS diagnosis_records (
                diagnosis_id TEXT PRIMARY KEY,
                image_id TEXT NOT NULL,
                patient_id TEXT,
                diagnosis_result TEXT,
                confidence REAL,
                model_version TEXT,
                performed_by TEXT,
                performed_at TEXT NOT NULL,
                notes TEXT,
                FOREIGN KEY (image_id) REFERENCES image_metadata(image_id)
            )
        ''')
        
        # Lab Reports table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS lab_reports (
                report_id TEXT PRIMARY KEY,
                diagnosis_id TEXT NOT NULL,
                image_id TEXT NOT NULL,
                patient_id TEXT,
                report_date TEXT NOT NULL,
                report_file TEXT,
                performed_by TEXT,
                diagnosis_result TEXT,
                confidence REAL,
                report_status TEXT DEFAULT 'generated',
                FOREIGN KEY (diagnosis_id) REFERENCES diagnosis_records(diagnosis_id),
                FOREIGN KEY (image_id) REFERENCES image_metadata(image_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized")
    
    
    def _hash_file(self, file_path: str) -> str:
        """
        Calculate SHA256 hash of file
        
        Args:
            file_path (str): Path to file
        
        Returns:
            str: File hash
        """
        import hashlib
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    
    def store_image(self, image_path: str, patient_id: str, hospital_id: str,
                   upload_by: str, image_type: str = "xray",
                   watermark_data: Dict = None) -> Tuple[bool, str, Optional[str]]:
        """
        Store image securely with encryption
        
        Args:
            image_path (str): Path to image file
            patient_id (str): Patient ID
            hospital_id (str): Hospital ID
            upload_by (str): User uploading image
            image_type (str): Type of image (xray, mri, ct, ultrasound)
            watermark_data (Dict): Watermark metadata
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, image_id)
        """
        try:
            # Read original image
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            # Calculate hash
            original_hash = self._hash_file(image_path)
            
            # Generate image ID
            image_id = secrets.token_hex(8)
            original_filename = Path(image_path).name
            
            # Encrypt image data
            encrypted_data = self.cipher.encrypt(image_data)
            
            # Store encrypted image
            file_size = len(image_data)
            storage_filename = f"{image_id}.enc"
            storage_location = str(self.storage_path / "watermarked" / storage_filename)
            
            with open(storage_location, 'wb') as f:
                f.write(encrypted_data)
            
            # Store metadata in database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            metadata_json = json.dumps({
                'image_type': image_type,
                'watermark_data': watermark_data or {},
                'upload_source': 'web_upload',
                'format': Path(image_path).suffix
            })
            
            cursor.execute('''
                INSERT INTO image_metadata
                (image_id, filename, original_filename, patient_id, hospital_id,
                 upload_date, upload_by, image_type, file_size, original_hash,
                 watermarked, encrypted, storage_location, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                image_id, storage_filename, original_filename, patient_id,
                hospital_id, datetime.now().isoformat(), upload_by, image_type,
                file_size, original_hash, 1, 1, storage_location, metadata_json
            ))
            
            conn.commit()
            conn.close()
            
            # Log audit
            self._log_access_audit(image_id, upload_by, "STORE", "upload",
                                  success=1, details="Image stored and encrypted")
            
            logger.info(f"Image stored: {image_id} ({file_size} bytes)")
            return True, "Image stored securely", image_id
        
        except Exception as e:
            logger.error(f"Error storing image: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def retrieve_image(self, image_id: str, user_id: str = None,
                      ip_address: str = None) -> Tuple[bool, Optional[bytes], Optional[Dict]]:
        """
        Retrieve and decrypt image
        
        Args:
            image_id (str): Image ID
            user_id (str): User requesting access
            ip_address (str): Client IP address
        
        Returns:
            Tuple[bool, Optional[bytes], Optional[Dict]]: (success, image_data, metadata)
        """
        try:
            # Get metadata
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT storage_location, metadata_json, patient_id, hospital_id
                FROM image_metadata WHERE image_id = ?
            ''', (image_id,))
            
            result = cursor.fetchone()
            
            if not result:
                self._log_access_audit(image_id, user_id, "RETRIEVE", "access",
                                      success=0, details="Image not found")
                return False, None, None
            
            storage_location, metadata_json, patient_id, hospital_id = result
            
            # Read encrypted data
            with open(storage_location, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt
            image_data = self.cipher.decrypt(encrypted_data)
            
            # Log access
            self._log_access_audit(image_id, user_id, "RETRIEVE", "access",
                                  success=1, details="Image retrieved",
                                  ip_address=ip_address)
            
            metadata = json.loads(metadata_json)
            
            logger.info(f"Image retrieved: {image_id} by user {user_id}")
            return True, image_data, metadata
        
        except Exception as e:
            logger.error(f"Error retrieving image: {str(e)}")
            self._log_access_audit(image_id, user_id, "RETRIEVE", "access",
                                  success=0, details=f"Error: {str(e)}")
            return False, None, None
    
    
    def get_image_metadata(self, image_id: str) -> Optional[Dict]:
        """
        Get image metadata without decryption
        
        Args:
            image_id (str): Image ID
        
        Returns:
            Optional[Dict]: Image metadata
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT image_id, original_filename, patient_id, hospital_id,
                       upload_date, upload_by, image_type, file_size,
                       watermarked, metadata_json
                FROM image_metadata WHERE image_id = ?
            ''', (image_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return None
            
            return {
                'image_id': result[0],
                'filename': result[1],
                'patient_id': result[2],
                'hospital_id': result[3],
                'upload_date': result[4],
                'upload_by': result[5],
                'type': result[6],
                'file_size': result[7],
                'watermarked': bool(result[8]),
                'metadata': json.loads(result[9])
            }
        
        except Exception as e:
            logger.error(f"Error getting metadata: {str(e)}")
            return None
    
    
    def list_images_by_user(self, user_id: str) -> List[Dict]:
        """
        Get list of images uploaded by a specific user (doctor/radiologist)
        
        Args:
            user_id (str): User ID of the doctor/radiologist
        
        Returns:
            List[Dict]: List of images with ID, filename, patient, hospital, date
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT image_id, original_filename, patient_id, hospital_id,
                       upload_date, image_type, file_size
                FROM image_metadata
                WHERE upload_by = ?
                ORDER BY upload_date DESC
            ''', (user_id,))
            
            results = cursor.fetchall()
            conn.close()
            
            images = []
            for row in results:
                images.append({
                    'image_id': row[0],
                    'filename': row[1],
                    'patient_id': row[2],
                    'hospital_id': row[3],
                    'upload_date': row[4],
                    'image_type': row[5],
                    'file_size': row[6]
                })
            
            return images
        
        except Exception as e:
            logger.error(f"Error listing images by user: {str(e)}")
            return []
    
    
    def store_diagnosis(self, image_id: str, patient_id: str, diagnosis_result: str,
                       confidence: float, model_version: str, performed_by: str,
                       notes: str = None) -> Tuple[bool, str, Optional[str]]:
        """
        Store diagnosis record
        
        Args:
            image_id (str): Image ID
            patient_id (str): Patient ID
            diagnosis_result (str): Diagnosis result
            confidence (float): Confidence score
            model_version (str): Model version used
            performed_by (str): Doctor/Radiologist who performed diagnosis
            notes (str): Additional notes
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, diagnosis_id)
        """
        try:
            diagnosis_id = secrets.token_hex(8)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO diagnosis_records
                (diagnosis_id, image_id, patient_id, diagnosis_result,
                 confidence, model_version, performed_by, performed_at, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                diagnosis_id, image_id, patient_id, diagnosis_result,
                confidence, model_version, performed_by,
                datetime.now().isoformat(), notes
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Diagnosis stored: {diagnosis_id}")
            return True, "Diagnosis stored", diagnosis_id
        
        except Exception as e:
            logger.error(f"Error storing diagnosis: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def get_diagnosis_history(self, image_id: str = None, patient_id: str = None) -> List[Dict]:
        """
        Get diagnosis history for image or patient
        
        Args:
            image_id (str): Image ID (optional)
            patient_id (str): Patient ID (optional)
        
        Returns:
            List[Dict]: Diagnosis records
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if image_id:
                cursor.execute('''
                    SELECT diagnosis_id, image_id, patient_id, diagnosis_result,
                           confidence, model_version, performed_by, performed_at, notes
                    FROM diagnosis_records WHERE image_id = ?
                    ORDER BY performed_at DESC
                ''', (image_id,))
            elif patient_id:
                cursor.execute('''
                    SELECT diagnosis_id, image_id, patient_id, diagnosis_result,
                           confidence, model_version, performed_by, performed_at, notes
                    FROM diagnosis_records WHERE patient_id = ?
                    ORDER BY performed_at DESC
                ''', (patient_id,))
            else:
                return []
            
            results = cursor.fetchall()
            conn.close()
            
            return [{
                'diagnosis_id': r[0],
                'image_id': r[1],
                'patient_id': r[2],
                'result': r[3],
                'confidence': r[4],
                'model_version': r[5],
                'performed_by': r[6],
                'timestamp': r[7],
                'notes': r[8]
            } for r in results]
        
        except Exception as e:
            logger.error(f"Error getting diagnosis history: {str(e)}")
            return []
    
    
    def store_report(self, diagnosis_id: str, image_id: str, patient_id: str,
                    report_file: str, performed_by: str, diagnosis_result: str,
                    confidence: float) -> Tuple[bool, str, Optional[str]]:
        """
        Store lab report metadata
        
        Args:
            diagnosis_id: Associated diagnosis ID
            image_id: Associated image ID
            patient_id: Patient ID
            report_file: Path/filename of report file
            performed_by: User ID of doctor
            diagnosis_result: Result (NORMAL/PNEUMONIA)
            confidence: Confidence score
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, report_id)
        """
        try:
            report_id = secrets.token_hex(8)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO lab_reports
                (report_id, diagnosis_id, image_id, patient_id, report_date,
                 report_file, performed_by, diagnosis_result, confidence, report_status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                report_id, diagnosis_id, image_id, patient_id,
                datetime.now().isoformat(), report_file, performed_by,
                diagnosis_result, confidence, 'generated'
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Report stored: {report_id}")
            return True, "Report stored", report_id
        
        except Exception as e:
            logger.error(f"Error storing report: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def get_user_reports(self, user_id: str) -> List[Dict]:
        """
        Get all reports for a user
        
        Args:
            user_id: User ID (doctor/radiologist)
        
        Returns:
            List[Dict]: Report records
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT report_id, diagnosis_id, image_id, patient_id, report_date,
                       report_file, diagnosis_result, confidence
                FROM lab_reports
                WHERE performed_by = ?
                ORDER BY report_date DESC
            ''', (user_id,))
            
            results = cursor.fetchall()
            conn.close()
            
            return [{
                'report_id': r[0],
                'diagnosis_id': r[1],
                'image_id': r[2],
                'patient_id': r[3],
                'report_date': r[4],
                'report_file': r[5],
                'diagnosis_result': r[6],
                'confidence': r[7]
            } for r in results]
        
        except Exception as e:
            logger.error(f"Error getting user reports: {str(e)}")
            return []
    
    
    def _log_access_audit(self, image_id: str, user_id: str, action: str,
                         access_type: str, success: int = 1, details: str = None,
                         ip_address: str = None):
        """
        Log access audit trail
        
        Args:
            image_id (str): Image ID
            user_id (str): User ID
            action (str): Action performed
            access_type (str): Type of access
            success (int): Success status
            details (str): Additional details
            ip_address (str): Client IP
        """
        try:
            audit_id = secrets.token_hex(8)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO access_audit
                (audit_id, image_id, user_id, action, access_type,
                 timestamp, ip_address, success, details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                audit_id, image_id, user_id, action, access_type,
                datetime.now().isoformat(), ip_address, success, details
            ))
            
            conn.commit()
            conn.close()
        
        except Exception as e:
            logger.error(f"Error logging access: {str(e)}")
    
    
    # ====================================================================
    # HOSPITAL MANAGEMENT
    # ====================================================================
    
    def add_hospital(self, name: str, city: str = "", state: str = "", 
                    country: str = "", phone: str = "", email: str = "") -> Tuple[bool, str, Optional[str]]:
        """
        Register a new hospital
        
        Args:
            name (str): Hospital name
            city (str): City
            state (str): State/Province
            country (str): Country
            phone (str): Phone number
            email (str): Email address
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, hospital_id)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if hospital already exists
            cursor.execute('SELECT hospital_id FROM hospitals WHERE name = ?', (name,))
            if cursor.fetchone():
                return False, "Hospital already registered", None
            
            # Generate hospital ID
            hospital_id = f"HSP_{secrets.token_hex(4).upper()}"
            
            # Insert hospital
            cursor.execute('''
                INSERT INTO hospitals 
                (hospital_id, name, city, state, country, phone, email, created_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                hospital_id, name, city, state, country, phone, email,
                datetime.now().isoformat(), 1
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Hospital registered: {name} (ID: {hospital_id})")
            return True, "Hospital registered successfully", hospital_id
        
        except Exception as e:
            logger.error(f"Error adding hospital: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def get_hospital(self, hospital_id: str) -> Optional[Dict]:
        """
        Get hospital information
        
        Args:
            hospital_id (str): Hospital ID
        
        Returns:
            Optional[Dict]: Hospital information or None
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT hospital_id, name, city, state, country, phone, email, created_at, is_active
                FROM hospitals WHERE hospital_id = ?
            ''', (hospital_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return {
                    'hospital_id': row[0],
                    'name': row[1],
                    'city': row[2],
                    'state': row[3],
                    'country': row[4],
                    'phone': row[5],
                    'email': row[6],
                    'created_at': row[7],
                    'is_active': row[8]
                }
            return None
        
        except Exception as e:
            logger.error(f"Error getting hospital: {str(e)}")
            return None
    
    
    def list_hospitals(self, active_only: bool = True) -> List[Dict]:
        """
        List all registered hospitals
        
        Args:
            active_only (bool): Only return active hospitals
        
        Returns:
            List[Dict]: List of hospitals
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if active_only:
                cursor.execute('''
                    SELECT hospital_id, name, city, state, country, phone, email, created_at, is_active
                    FROM hospitals WHERE is_active = 1 ORDER BY name
                ''')
            else:
                cursor.execute('''
                    SELECT hospital_id, name, city, state, country, phone, email, created_at, is_active
                    FROM hospitals ORDER BY name
                ''')
            
            rows = cursor.fetchall()
            conn.close()
            
            hospitals = []
            for row in rows:
                hospitals.append({
                    'hospital_id': row[0],
                    'name': row[1],
                    'city': row[2],
                    'state': row[3],
                    'country': row[4],
                    'phone': row[5],
                    'email': row[6],
                    'created_at': row[7],
                    'is_active': row[8]
                })
            
            return hospitals
        
        except Exception as e:
            logger.error(f"Error listing hospitals: {str(e)}")
            return []
    
    
    # ====================================================================
    # PATIENT MANAGEMENT
    # ====================================================================
    
    def register_or_update_patient(self, patient_id: str, patient_name: str, 
                                   hospital_id: str = None, date_of_birth: str = None, 
                                   gender: str = None) -> Tuple[bool, str, Optional[str]]:
        """
        Register or update patient information
        
        Args:
            patient_id (str): Patient ID
            patient_name (str): Full name of patient
            hospital_id (str): Associated hospital ID
            date_of_birth (str): Date of birth (YYYY-MM-DD)
            gender (str): Gender (M/F/Other)
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, patient_id)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if patient exists
            cursor.execute('SELECT patient_id FROM patients WHERE patient_id = ?', (patient_id,))
            existing = cursor.fetchone()
            
            if existing:
                # Update existing patient
                cursor.execute('''
                    UPDATE patients
                    SET patient_name = ?, hospital_id = ?, date_of_birth = ?, gender = ?
                    WHERE patient_id = ?
                ''', (patient_name, hospital_id, date_of_birth, gender, patient_id))
            else:
                # Insert new patient
                cursor.execute('''
                    INSERT INTO patients 
                    (patient_id, patient_name, hospital_id, date_of_birth, gender, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (patient_id, patient_name, hospital_id, date_of_birth, gender, 
                      datetime.now().isoformat()))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Patient registered/updated: {patient_id} - {patient_name}")
            return True, "Patient registered/updated successfully", patient_id
        
        except Exception as e:
            logger.error(f"Error registering patient: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def get_patient_name(self, patient_id: str) -> str:
        """
        Get patient name by patient ID
        
        Args:
            patient_id (str): Patient ID
        
        Returns:
            str: Patient name or patient_id if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT patient_name FROM patients WHERE patient_id = ?', (patient_id,))
            result = cursor.fetchone()
            conn.close()
            
            return result[0] if result else patient_id
        
        except Exception as e:
            logger.error(f"Error getting patient name: {str(e)}")
            return patient_id
    
    
    def get_patient_info(self, patient_id: str) -> Optional[Dict]:
        """
        Get complete patient information
        
        Args:
            patient_id (str): Patient ID
        
        Returns:
            Optional[Dict]: Patient information or None if not found
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute(
                'SELECT patient_id, patient_name, date_of_birth, gender, hospital_id, created_at FROM patients WHERE patient_id = ?',
                (patient_id,)
            )
            result = cursor.fetchone()
            conn.close()
            
            if result:
                return {
                    'patient_id': result[0],
                    'patient_name': result[1],
                    'date_of_birth': result[2],
                    'gender': result[3],
                    'hospital_id': result[4],
                    'created_at': result[5]
                }
            return None
        
        except Exception as e:
            logger.error(f"Error getting patient info: {str(e)}")
            return None
