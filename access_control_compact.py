"""
Access Control Module - COMPACT
User authentication, JWT tokens, role-based permissions
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from enum import Enum
from typing import Tuple, Dict, Optional
import json
import logging

logger = logging.getLogger(__name__)

# Roles and Permissions
class UserRole(Enum):
    ADMIN = "admin"
    DOCTOR = "doctor"
    PATIENT = "patient"
    RADIOLOGIST = "radiologist"

class Permission(Enum):
    VIEW_IMAGE = "view_image"
    UPLOAD_IMAGE = "upload_image"
    RUN_DIAGNOSIS = "run_diagnosis"
    VIEW_DIAGNOSIS = "view_diagnosis"
    MANAGE_USERS = "manage_users"
    VIEW_AUDIT_LOG = "view_audit_log"

# Role-Permission Mapping
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [Permission.VIEW_IMAGE, Permission.UPLOAD_IMAGE, Permission.RUN_DIAGNOSIS, 
                     Permission.VIEW_DIAGNOSIS, Permission.MANAGE_USERS, Permission.VIEW_AUDIT_LOG],
    UserRole.DOCTOR: [Permission.VIEW_IMAGE, Permission.UPLOAD_IMAGE, Permission.RUN_DIAGNOSIS, 
                      Permission.VIEW_DIAGNOSIS, Permission.VIEW_AUDIT_LOG],
    UserRole.RADIOLOGIST: [Permission.VIEW_IMAGE, Permission.RUN_DIAGNOSIS, 
                           Permission.VIEW_DIAGNOSIS, Permission.VIEW_AUDIT_LOG],
    UserRole.PATIENT: [Permission.VIEW_IMAGE, Permission.VIEW_DIAGNOSIS]
}

class AccessControl:
    def __init__(self, db_path: str = "access_control.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Create tables: users, sessions, audit_log"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id TEXT PRIMARY KEY, username TEXT UNIQUE, email TEXT UNIQUE,
            password_hash TEXT, salt TEXT, role TEXT, is_active INTEGER DEFAULT 1,
            created_at TEXT, last_login TEXT, metadata TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS sessions (
            session_id TEXT PRIMARY KEY, user_id TEXT, token TEXT,
            created_at TEXT, expires_at TEXT, ip_address TEXT, user_agent TEXT)''')
        
        cursor.execute('''CREATE TABLE IF NOT EXISTS audit_log (
            log_id TEXT PRIMARY KEY, user_id TEXT, action TEXT, details TEXT,
            timestamp TEXT, ip_address TEXT, status TEXT)''')
        
        conn.commit()
        conn.close()
    
    def _hash_password(self, password: str) -> Tuple[str, str]:
        """Hash password with salt using PBKDF2"""
        salt = secrets.token_hex(32)
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), 
                                       salt.encode(), 100000).hex()
        return pwd_hash, salt
    
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """Verify password against hash"""
        pwd_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), 
                                       salt.encode(), 100000).hex()
        return pwd_hash == stored_hash
    
    def register_user(self, username: str, email: str, password: str,
                     role: UserRole = UserRole.PATIENT) -> Tuple[bool, str, Optional[str]]:
        """Register new user"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT user_id FROM users WHERE username = ? OR email = ?',
                          (username, email))
            if cursor.fetchone():
                return False, "User exists", None
            
            pwd_hash, salt = self._hash_password(password)
            user_id = secrets.token_hex(8)
            
            cursor.execute('''INSERT INTO users 
                (user_id, username, email, password_hash, salt, role, created_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                (user_id, username, email, pwd_hash, salt, role.value,
                 datetime.now().isoformat(), json.dumps({})))
            
            conn.commit()
            conn.close()
            logger.info(f"User registered: {username}")
            return True, "Registered", user_id
        except Exception as e:
            return False, str(e), None
    
    def login(self, username: str, password: str, ip_address: str = None) -> Tuple[bool, str, Optional[Dict]]:
        """User login - return JWT token"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT user_id, password_hash, salt, role, is_active FROM users WHERE username = ?',
                          (username,))
            user = cursor.fetchone()
            
            if not user or not user[4] or not self._verify_password(password, user[1], user[2]):
                return False, "Invalid credentials", None
            
            user_id, _, _, role, _ = user
            
            # Create session/token
            session_id = secrets.token_hex(16)
            token = secrets.token_urlsafe(32)
            created_at = datetime.now()
            expires_at = created_at + timedelta(hours=24)
            
            cursor.execute('''INSERT INTO sessions 
                (session_id, user_id, token, created_at, expires_at, ip_address)
                VALUES (?, ?, ?, ?, ?, ?)''',
                (session_id, user_id, token, created_at.isoformat(),
                 expires_at.isoformat(), ip_address))
            
            cursor.execute('UPDATE users SET last_login = ? WHERE user_id = ?',
                          (created_at.isoformat(), user_id))
            
            conn.commit()
            conn.close()
            
            self.log_audit(user_id, "LOGIN", f"User {username} logged in")
            logger.info(f"User logged in: {username}")
            
            return True, "Login success", {
                'session_id': session_id, 'token': token, 'user_id': user_id,
                'username': username, 'role': role, 'expires_at': expires_at.isoformat()
            }
        except Exception as e:
            return False, str(e), None
    
    def verify_token(self, token: str) -> Tuple[bool, Optional[Dict]]:
        """Verify JWT token validity"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''SELECT s.user_id, s.expires_at, u.username, u.role, u.is_active
                FROM sessions s JOIN users u ON s.user_id = u.user_id WHERE s.token = ?''', (token,))
            
            session = cursor.fetchone()
            conn.close()
            
            if not session:
                return False, None
            
            user_id, expires_at, username, role, is_active = session
            
            if not is_active or datetime.now() > datetime.fromisoformat(expires_at):
                return False, None
            
            return True, {'user_id': user_id, 'username': username, 'role': role}
        except:
            return False, None
    
    def check_permission(self, user_id: str, permission: Permission) -> bool:
        """Check if user has permission"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute('SELECT role FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return False
            
            role = UserRole(result[0])
            return permission in ROLE_PERMISSIONS.get(role, [])
        except:
            return False
    
    def log_audit(self, user_id: str, action: str, details: str = None, ip_address: str = None):
        """Log audit event"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''INSERT INTO audit_log
                (log_id, user_id, action, details, timestamp, ip_address, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (secrets.token_hex(8), user_id, action, details,
                 datetime.now().isoformat(), ip_address, "success"))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Audit log error: {str(e)}")
