"""
Watermarking Module - COMPACT
DWT-based invisible watermarking with tamper detection
"""

import cv2
import numpy as np
import pywt
import hashlib
import json
from datetime import datetime
from typing import Tuple, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class MedicalImageWatermark:
    def __init__(self, wavelet='db4', strength=0.5):
        """Initialize watermarking with DWT"""
        self.wavelet = wavelet
        self.strength = strength
        self.max_metadata_length = 256
    
    def _create_watermark_data(self, patient_id: str, hospital_id: str,
                              timestamp: str = None) -> Dict:
        """Create watermark metadata with SHA-256 hash"""
        if timestamp is None:
            timestamp = datetime.now().isoformat()
        
        watermark_data = {
            'patient_id': str(patient_id),
            'hospital_id': str(hospital_id),
            'timestamp': timestamp,
            'version': '1.0'
        }
        
        # Create hash for tamper detection
        data_str = json.dumps(watermark_data, sort_keys=True)
        data_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
        watermark_data['hash'] = data_hash
        
        return watermark_data
    
    def _string_to_binary(self, text: str) -> np.ndarray:
        """Convert string to binary array"""
        binary = ''.join(format(ord(c), '08b') for c in text)
        return np.array([int(bit) for bit in binary], dtype=np.float32)
    
    def _binary_to_string(self, binary: np.ndarray) -> str:
        """Convert binary array back to string"""
        binary_str = ''.join(str(int(bit)) for bit in binary)
        binary_str = binary_str[:len(binary_str) - (len(binary_str) % 8)]
        
        return ''.join(chr(int(binary_str[i:i+8], 2))
                      for i in range(0, len(binary_str), 8))
    
    def embed_watermark(self, image_path: str, patient_id: str,
                       hospital_id: str, output_path: str) -> Tuple[bool, Dict]:
        """Embed invisible watermark using DWT (Discrete Wavelet Transform)"""
        try:
            # Read image
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                logger.error(f"Failed to read image: {image_path}")
                return False, {}
            
            image = image.astype(np.float32)
            
            # Create watermark data with hash
            watermark_data = self._create_watermark_data(patient_id, hospital_id)
            logger.info(f"Watermark created: {watermark_data}")
            
            # Convert to binary
            metadata_json = json.dumps(watermark_data)
            if len(metadata_json) > self.max_metadata_length:
                metadata_json = metadata_json[:self.max_metadata_length]
            
            watermark_binary = self._string_to_binary(metadata_json)
            watermark_binary = 2 * watermark_binary - 1  # Normalize to [-1, 1]
            
            # Apply 2D DWT
            coeffs = pywt.dwt2(image, self.wavelet)
            cA, (cH, cV, cD) = coeffs
            
            # Embed in diagonal coefficients (least visible)
            watermark_repeated = np.tile(watermark_binary,
                                        int(np.ceil(cD.size / len(watermark_binary))))
            watermark_repeated = watermark_repeated[:cD.size].reshape(cD.shape)
            
            cD_watermarked = cD + self.strength * watermark_repeated
            
            # Reconstruct image
            coeffs_watermarked = (cA, (cH, cV, cD_watermarked))
            watermarked_image = pywt.idwt2(coeffs_watermarked, self.wavelet)
            
            # Save
            watermarked_image = np.clip(watermarked_image, 0, 255).astype(np.uint8)
            cv2.imwrite(output_path, watermarked_image)
            logger.info(f"Watermarked image saved: {output_path}")
            
            return True, watermark_data
        except Exception as e:
            logger.error(f"Watermark error: {str(e)}")
            return False, {}
    
    def extract_watermark(self, image_path: str) -> Tuple[bool, Optional[Dict]]:
        """Extract watermark from watermarked image"""
        try:
            watermarked_image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if watermarked_image is None:
                return False, None
            
            watermarked_image = watermarked_image.astype(np.float32)
            
            # Apply 2D DWT
            coeffs = pywt.dwt2(watermarked_image, self.wavelet)
            cA, (cH, cV, cD) = coeffs
            
            # Extract from diagonal
            watermark_extracted = cD.flatten()
            watermark_extracted = (watermark_extracted > 0).astype(float)
            
            # Convert back to string
            metadata_json = self._binary_to_string(watermark_extracted)
            watermark_data = json.loads(metadata_json)
            
            logger.info(f"Watermark extracted: {watermark_data}")
            return True, watermark_data
        except Exception as e:
            logger.error(f"Extract error: {str(e)}")
            return False, None
    
    def verify_watermark_integrity(self, watermark_data: Dict) -> Tuple[bool, str]:
        """Verify watermark hasn't been tampered (SHA-256 hash check)"""
        try:
            original_hash = watermark_data.get('hash')
            data_copy = {k: v for k, v in watermark_data.items() if k != 'hash'}
            
            # Recalculate hash
            data_str = json.dumps(data_copy, sort_keys=True)
            recalculated_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
            
            if original_hash == recalculated_hash:
                return True, "✓ Watermark verified - No tampering"
            else:
                return False, "✗ ALERT: Watermark tampered!"
        except Exception as e:
            logger.error(f"Verification error: {str(e)}")
            return False, str(e)
    
    def get_watermark_info(self, image_path: str) -> Dict:
        """Get complete watermark info with verification status"""
        success, watermark_data = self.extract_watermark(image_path)
        
        if not success or watermark_data is None:
            return {'success': False, 'message': 'Failed to extract'}
        
        is_valid, msg = self.verify_watermark_integrity(watermark_data)
        
        return {
            'success': True,
            'watermark_data': watermark_data,
            'integrity_valid': is_valid,
            'message': msg,
            'patient_id': watermark_data.get('patient_id'),
            'hospital_id': watermark_data.get('hospital_id'),
            'timestamp': watermark_data.get('timestamp')
        }
