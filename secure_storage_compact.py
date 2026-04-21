"""
Secure Storage Module - COMPACT
AES-128 encryption, encrypted storage, diagnosis records
"""

import os
import sqlite3
import json
import secrets
from pathlib import Path
from datetime import datetime
from typing import Tuple, Dict, Optional, List
from cryptography.fernet import Fernet
import logging

logger = logging.getLogger(__name__)

class SecureStorage:
    def __init__(self, storage_path: str = "secure_storage", db_path: str = "storage.db"):
        self.storage_path = Path(storage_path)
        self.db_path = db_path
        self.storage_path.mkdir(exist_ok=True)
        (self.storage_path / "watermarked").mkdir(exist_ok=True)
        
        # Load or create encryption key
        key_file = self.storage_path / ".key"
        if key_file.exists():
            with open(key_file, 'rb') as f:
                self.key = f.read()
        else:
            self.key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(self.key)
        
        self.cipher = Fernet(self.key)
        self.init_database()
    
    def init_database(self):
        """Create tables: hospitals, patients, image_metadata, diagnosis_records, lab_reports"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS hospitals (
            hospital_id TEXT PRIMARY KEY, name TEXT, city TEXT, state TEXT,
            country TEXT, phone TEXT, email TEXT, created_at TEXT, is_active INTEGER DEFAULT 1)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS patients (
            patient_id TEXT PRIMARY KEY, patient_name TEXT, date_of_birth TEXT,
            gender TEXT, hospital_id TEXT, created_at TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS image_metadata (
            image_id TEXT PRIMARY KEY, filename TEXT, original_filename TEXT,
            patient_id TEXT, hospital_id TEXT, upload_date TEXT, upload_by TEXT,
            image_type TEXT, file_size INTEGER, watermarked INTEGER DEFAULT 0,
            encrypted INTEGER DEFAULT 1, storage_location TEXT, metadata_json TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS access_audit (
            audit_id TEXT PRIMARY KEY, image_id TEXT, user_id TEXT, action TEXT,
            timestamp TEXT, ip_address TEXT, success INTEGER, details TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS diagnosis_records (
            diagnosis_id TEXT PRIMARY KEY, image_id TEXT, patient_id TEXT,
            diagnosis_result TEXT, confidence REAL, model_version TEXT,
            performed_by TEXT, performed_at TEXT, notes TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS lab_reports (
            report_id TEXT PRIMARY KEY, diagnosis_id TEXT, image_id TEXT,
            patient_id TEXT, report_date TEXT, report_file TEXT,
            performed_by TEXT, diagnosis_result TEXT, confidence REAL)''')
        
        conn.commit()
        conn.close()
    
    def store_image(self, image_path: str, patient_id: str, hospital_id: str,
                   upload_by: str, image_type: str = "xray",
                   watermark_data: Dict = None) -> Tuple[bool, str, Optional[str]]:
        """Store image encrypted with watermark metadata"""
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            
            image_id = secrets.token_hex(8)
            storage_filename = f"{image_id}.enc"
            storage_location = str(self.storage_path / "watermarked" / storage_filename)
            
            # Encrypt image
            encrypted_data = self.cipher.encrypt(image_data)
            with open(storage_location, 'wb') as f:
                f.write(encrypted_data)
            
            # Store metadata
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            metadata_json = json.dumps({
                'image_type': image_type,
                'watermark_data': watermark_data or {}
            })
            
            cursor.execute('''INSERT INTO image_metadata
                (image_id, filename, original_filename, patient_id, hospital_id,
                 upload_date, upload_by, image_type, file_size, watermarked,
                 encrypted, storage_location, metadata_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (image_id, storage_filename, Path(image_path).name, patient_id,
                 hospital_id, datetime.now().isoformat(), upload_by, image_type,
                 len(image_data), 1, 1, storage_location, metadata_json))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Image stored: {image_id}")
            return True, "Stored", image_id
        except Exception as e:
            return False, str(e), None
    
    def retrieve_image(self, image_id: str, user_id: str = None,
                      ip_address: str = None) -> Tuple[bool, Optional[bytes], Optional[Dict]]:
        """Retrieve and decrypt image"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT storage_location, metadata_json FROM image_metadata WHERE image_id = ?',
                          (image_id,))
            result = cursor.fetchone()
            
            if not result:
                return False, None, None
            
            storage_location, metadata_json = result
            
            with open(storage_location, 'rb') as f:
                encrypted_data = f.read()
            
            image_data = self.cipher.decrypt(encrypted_data)
            metadata = json.loads(metadata_json)
            
            # Log access
            cursor.execute('''INSERT INTO access_audit
                (audit_id, image_id, user_id, action, timestamp, ip_address, success, details)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (secrets.token_hex(8), image_id, user_id, "RETRIEVE",
                 datetime.now().isoformat(), ip_address, 1, "Image retrieved"))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Image retrieved: {image_id}")
            return True, image_data, metadata
        except Exception as e:
            logger.error(f"Retrieve error: {str(e)}")
            return False, None, None
    
    def get_image_metadata(self, image_id: str) -> Optional[Dict]:
        """Get image metadata without decryption"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''SELECT image_id, original_filename, patient_id, hospital_id,
                upload_date, upload_by, image_type, file_size, watermarked, metadata_json
                FROM image_metadata WHERE image_id = ?''', (image_id,))
            
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return None
            
            return {
                'image_id': result[0], 'filename': result[1], 'patient_id': result[2],
                'hospital_id': result[3], 'upload_date': result[4], 'upload_by': result[5],
                'type': result[6], 'file_size': result[7], 'watermarked': bool(result[8]),
                'metadata': json.loads(result[9])
            }
        except Exception as e:
            logger.error(f"Metadata error: {str(e)}")
            return None
    
    def store_diagnosis(self, image_id: str, patient_id: str, diagnosis_result: str,
                       confidence: float, model_version: str, performed_by: str,
                       notes: str = None) -> Tuple[bool, str, Optional[str]]:
        """Store diagnosis record"""
        try:
            diagnosis_id = secrets.token_hex(8)
            
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''INSERT INTO diagnosis_records
                (diagnosis_id, image_id, patient_id, diagnosis_result,
                 confidence, model_version, performed_by, performed_at, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (diagnosis_id, image_id, patient_id, diagnosis_result,
                 confidence, model_version, performed_by,
                 datetime.now().isoformat(), notes))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Diagnosis stored: {diagnosis_id}")
            return True, "Stored", diagnosis_id
        except Exception as e:
            return False, str(e), None
    
    def get_diagnosis_history(self, image_id: str = None) -> List[Dict]:
        """Get diagnosis history for image"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if image_id:
                cursor.execute('''SELECT diagnosis_id, image_id, patient_id, diagnosis_result,
                    confidence, performed_by, performed_at, notes
                    FROM diagnosis_records WHERE image_id = ? ORDER BY performed_at DESC''',
                    (image_id,))
            else:
                return []
            
            results = cursor.fetchall()
            conn.close()
            
            return [{'diagnosis_id': r[0], 'result': r[3], 'confidence': r[4],
                    'performed_by': r[5], 'timestamp': r[6]} for r in results]
        except Exception as e:
            logger.error(f"History error: {str(e)}")
            return []
    
    def list_hospitals(self, active_only: bool = True) -> List[Dict]:
        """Get list of hospitals"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if active_only:
                cursor.execute('SELECT hospital_id, name, city, state, country FROM hospitals WHERE is_active = 1')
            else:
                cursor.execute('SELECT hospital_id, name, city, state, country FROM hospitals')
            
            results = cursor.fetchall()
            conn.close()
            
            return [{'hospital_id': r[0], 'name': r[1], 'city': r[2], 'state': r[3], 'country': r[4]}
                   for r in results]
        except Exception as e:
            logger.error(f"Hospitals error: {str(e)}")
            return []
