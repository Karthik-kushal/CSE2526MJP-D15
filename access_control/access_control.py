"""
Access Control Module for Medical Image System
Handles user authentication, role-based permissions, and JWT tokens
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Dict, Optional, List, Tuple
from enum import Enum
import logging
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class UserRole(Enum):
    """User roles in the system"""
    ADMIN = "admin"           # Full access, manage users
    DOCTOR = "doctor"         # View + diagnose images
    PATIENT = "patient"       # View only own images
    RADIOLOGIST = "radiologist"  # Expert analysis


class Permission(Enum):
    """Available permissions"""
    VIEW_IMAGE = "view_image"
    UPLOAD_IMAGE = "upload_image"
    RUN_DIAGNOSIS = "run_diagnosis"
    VIEW_DIAGNOSIS = "view_diagnosis"
    MANAGE_USERS = "manage_users"
    VIEW_AUDIT_LOG = "view_audit_log"


# Role-based permission mapping
ROLE_PERMISSIONS = {
    UserRole.ADMIN: [
        Permission.VIEW_IMAGE,
        Permission.UPLOAD_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.MANAGE_USERS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.DOCTOR: [
        Permission.VIEW_IMAGE,
        Permission.UPLOAD_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.RADIOLOGIST: [
        Permission.VIEW_IMAGE,
        Permission.RUN_DIAGNOSIS,
        Permission.VIEW_DIAGNOSIS,
        Permission.VIEW_AUDIT_LOG
    ],
    UserRole.PATIENT: [
        Permission.VIEW_IMAGE,
        Permission.UPLOAD_IMAGE,
        Permission.VIEW_DIAGNOSIS
    ]
}


class AccessControl:
    """
    Access control system for managing users, roles, and permissions
    """
    
    def __init__(self, db_path: str = "access_control.db"):
        """
        Initialize access control system
        
        Args:
            db_path (str): Path to SQLite database
        """
        self.db_path = db_path
        self.init_database()
        self.salt_length = 32  # Bytes for password salt
    
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id TEXT PRIMARY KEY,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                role TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                created_at TEXT NOT NULL,
                last_login TEXT,
                metadata TEXT
            )
        ''')
        
        # Sessions table (for JWT tokens)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                token TEXT NOT NULL,
                created_at TEXT NOT NULL,
                expires_at TEXT NOT NULL,
                ip_address TEXT,
                user_agent TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Audit log table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS audit_log (
                log_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                action TEXT NOT NULL,
                resource TEXT,
                details TEXT,
                timestamp TEXT NOT NULL,
                ip_address TEXT,
                status TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        # Image access permissions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS image_access (
                access_id TEXT PRIMARY KEY,
                image_id TEXT NOT NULL,
                user_id TEXT NOT NULL,
                access_type TEXT NOT NULL,
                granted_at TEXT NOT NULL,
                granted_by TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        ''')
        
        conn.commit()
        conn.close()
        logger.info("Database initialized")
    
    
    def _hash_password(self, password: str) -> Tuple[str, str]:
        """
        Hash password with salt
        
        Args:
            password (str): Plain text password
        
        Returns:
            Tuple[str, str]: (password_hash, salt)
        """
        salt = secrets.token_hex(self.salt_length)
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            100000  # Number of iterations
        ).hex()
        return password_hash, salt
    
    
    def _verify_password(self, password: str, stored_hash: str, salt: str) -> bool:
        """
        Verify password against stored hash
        
        Args:
            password (str): Plain text password to verify
            stored_hash (str): Stored password hash
            salt (str): Stored salt
        
        Returns:
            bool: True if password matches
        """
        password_hash = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode(),
            salt.encode(),
            100000
        ).hex()
        return password_hash == stored_hash
    
    
    def register_user(self, username: str, email: str, password: str, 
                     role: UserRole = UserRole.PATIENT,
                     metadata: Dict = None) -> Tuple[bool, str, Optional[str]]:
        """
        Register a new user
        
        Args:
            username (str): Username
            email (str): Email address
            password (str): Password
            role (UserRole): User role
            metadata (Dict): Additional metadata
        
        Returns:
            Tuple[bool, str, Optional[str]]: (success, message, user_id)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Check if user exists
            cursor.execute('SELECT user_id FROM users WHERE username = ? OR email = ?',
                         (username, email))
            if cursor.fetchone():
                return False, "User already exists", None
            
            # Hash password
            password_hash, salt = self._hash_password(password)
            
            # Generate user ID
            user_id = secrets.token_hex(8)
            
            # Insert user
            cursor.execute('''
                INSERT INTO users 
                (user_id, username, email, password_hash, salt, role, created_at, metadata)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id, username, email, password_hash, salt, 
                role.value, datetime.now().isoformat(),
                json.dumps(metadata or {})
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"User registered: {username} (ID: {user_id})")
            return True, "User registered successfully", user_id
        
        except Exception as e:
            logger.error(f"Error registering user: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def login(self, username: str, password: str, 
             ip_address: str = None, user_agent: str = None) -> Tuple[bool, str, Optional[Dict]]:
        """
        User login
        
        Args:
            username (str): Username
            password (str): Password
            ip_address (str): Client IP address
            user_agent (str): User agent string
        
        Returns:
            Tuple[bool, str, Optional[Dict]]: (success, message, session_info)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get user
            cursor.execute('''
                SELECT user_id, password_hash, salt, role, is_active 
                FROM users WHERE username = ?
            ''', (username,))
            
            user = cursor.fetchone()
            if not user:
                return False, "Invalid username or password", None
            
            user_id, stored_hash, salt, role, is_active = user
            
            # Check if active
            if not is_active:
                return False, "User account is inactive", None
            
            # Verify password
            if not self._verify_password(password, stored_hash, salt):
                self._log_audit("login_failed", username, "Invalid password", ip_address)
                return False, "Invalid username or password", None
            
            # Create session
            session_id = secrets.token_hex(16)
            token = secrets.token_urlsafe(32)
            created_at = datetime.now()
            expires_at = created_at + timedelta(hours=24)
            
            # Insert session
            cursor.execute('''
                INSERT INTO sessions 
                (session_id, user_id, token, created_at, expires_at, ip_address, user_agent)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                session_id, user_id, token, 
                created_at.isoformat(), expires_at.isoformat(),
                ip_address, user_agent
            ))
            
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = ? WHERE user_id = ?
            ''', (created_at.isoformat(), user_id))
            
            conn.commit()
            conn.close()
            
            # Log successful login
            self._log_audit(user_id, "login_success", f"User {username} logged in", ip_address)
            
            logger.info(f"User logged in: {username}")
            
            return True, "Login successful", {
                'session_id': session_id,
                'token': token,
                'user_id': user_id,
                'username': username,
                'role': role,
                'expires_at': expires_at.isoformat()
            }
        
        except Exception as e:
            logger.error(f"Error logging in: {str(e)}")
            return False, f"Error: {str(e)}", None
    
    
    def verify_token(self, token: str) -> Tuple[bool, Optional[Dict]]:
        """
        Verify and decode JWT token
        
        Args:
            token (str): JWT token
        
        Returns:
            Tuple[bool, Optional[Dict]]: (is_valid, user_info)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Get session
            cursor.execute('''
                SELECT s.user_id, s.expires_at, u.username, u.role, u.is_active
                FROM sessions s
                JOIN users u ON s.user_id = u.user_id
                WHERE s.token = ?
            ''', (token,))
            
            session = cursor.fetchone()
            conn.close()
            
            if not session:
                return False, None
            
            user_id, expires_at, username, role, is_active = session
            
            # Check expiration
            expires_dt = datetime.fromisoformat(expires_at)
            if datetime.now() > expires_dt:
                return False, None
            
            # Check if user active
            if not is_active:
                return False, None
            
            return True, {
                'user_id': user_id,
                'username': username,
                'role': role
            }
        
        except Exception as e:
            logger.error(f"Error verifying token: {str(e)}")
            return False, None
    
    
    def check_permission(self, user_id: str, permission: Permission) -> bool:
        """
        Check if user has specific permission
        
        Args:
            user_id (str): User ID
            permission (Permission): Permission to check
        
        Returns:
            bool: True if user has permission
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT role FROM users WHERE user_id = ?', (user_id,))
            result = cursor.fetchone()
            conn.close()
            
            if not result:
                return False
            
            role = UserRole(result[0])
            permissions = ROLE_PERMISSIONS.get(role, [])
            
            return permission in permissions
        
        except Exception as e:
            logger.error(f"Error checking permission: {str(e)}")
            return False
    
    
    def grant_image_access(self, image_id: str, user_id: str, 
                          access_type: str = "view", granted_by: str = None) -> Tuple[bool, str]:
        """
        Grant access to specific image
        
        Args:
            image_id (str): Image ID
            user_id (str): User ID
            access_type (str): Type of access (view, edit, delete)
            granted_by (str): User ID who granted access
        
        Returns:
            Tuple[bool, str]: (success, message)
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            access_id = secrets.token_hex(8)
            
            cursor.execute('''
                INSERT INTO image_access 
                (access_id, image_id, user_id, access_type, granted_at, granted_by)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                access_id, image_id, user_id, access_type,
                datetime.now().isoformat(), granted_by
            ))
            
            conn.commit()
            conn.close()
            
            logger.info(f"Image access granted: {user_id} -> {image_id}")
            return True, "Access granted"
        
        except Exception as e:
            logger.error(f"Error granting access: {str(e)}")
            return False, f"Error: {str(e)}"
    
    
    def _log_audit(self, user_id: str, action: str, details: str = None, ip_address: str = None):
        """
        Log audit event
        
        Args:
            user_id (str): User ID
            action (str): Action performed
            details (str): Details about action
            ip_address (str): Client IP address
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            log_id = secrets.token_hex(8)
            
            cursor.execute('''
                INSERT INTO audit_log 
                (log_id, user_id, action, details, timestamp, ip_address, status)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                log_id, user_id, action, details,
                datetime.now().isoformat(), ip_address, "success"
            ))
            
            conn.commit()
            conn.close()
        
        except Exception as e:
            logger.error(f"Error logging audit: {str(e)}")
    
    
    def log_audit(self, user_id: str, action: str, details: str = None, ip_address: str = None):
        """
        Public method to log audit events
        
        Args:
            user_id (str): User ID performing the action
            action (str): Action performed (e.g., LOGIN, UPLOAD_IMAGE, RUN_DIAGNOSIS, CREATE_USER, SUSPEND_USER)
            details (str): Optional details about the action
            ip_address (str): Optional client IP address
        """
        self._log_audit(user_id, action, details, ip_address)
    
    
    def get_user_info(self, user_id: str) -> Optional[Dict]:
        """
        Get user information
        
        Args:
            user_id (str): User ID
        
        Returns:
            Optional[Dict]: User information
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT user_id, username, email, role, is_active, created_at, last_login
                FROM users WHERE user_id = ?
            ''', (user_id,))
            
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                return None
            
            return {
                'user_id': user[0],
                'username': user[1],
                'email': user[2],
                'role': user[3],
                'is_active': bool(user[4]),
                'created_at': user[5],
                'last_login': user[6]
            }
        
        except Exception as e:
            logger.error(f"Error getting user info: {str(e)}")
            return None
    
    
    def list_users_by_role(self, role: str, active_only: bool = True) -> List[Dict]:
        """
        List users by role
        
        Args:
            role (str): User role (patient, doctor, radiologist, admin)
            active_only (bool): Only return active users
        
        Returns:
            List[Dict]: List of users
        """
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            if active_only:
                cursor.execute('''
                    SELECT user_id, username, email, role, is_active, created_at, last_login
                    FROM users WHERE role = ? AND is_active = 1 ORDER BY username
                ''', (role,))
            else:
                cursor.execute('''
                    SELECT user_id, username, email, role, is_active, created_at, last_login
                    FROM users WHERE role = ? ORDER BY username
                ''', (role,))
            
            rows = cursor.fetchall()
            conn.close()
            
            users = []
            for row in rows:
                users.append({
                    'user_id': row[0],
                    'username': row[1],
                    'email': row[2],
                    'role': row[3],
                    'is_active': bool(row[4]),
                    'created_at': row[5],
                    'last_login': row[6]
                })
            
            return users
        
        except Exception as e:
            logger.error(f"Error listing users by role: {str(e)}")
            return []
