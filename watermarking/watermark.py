"""
Digital Watermarking Module for Medical Images
Uses Discrete Wavelet Transform (DWT) for invisible watermarking
Embeds patient info, hospital ID, timestamp, and tamper detection hash
"""

import cv2
import numpy as np
import pywt
import hashlib
import json
from datetime import datetime
from typing import Dict, Tuple, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class MedicalImageWatermark:
    """
    Watermarking system for medical images using DWT
    Embeds: Patient ID, Hospital ID, Timestamp, Hash
    """
    
    def __init__(self, wavelet='db4', strength=0.5):
        """
        Initialize watermarking system
        
        Args:
            wavelet (str): Wavelet type (db4, db8, bior4.4, etc.)
            strength (float): Watermark strength (0.0-1.0)
        """
        self.wavelet = wavelet
        self.strength = strength
        self.max_metadata_length = 256  # Max characters for metadata
    
    
    def _create_watermark_data(self, patient_id: str, hospital_id: str, 
                               timestamp: str = None) -> Dict:
        """
        Create watermark metadata dictionary
        
        Args:
            patient_id (str): Unique patient identifier
            hospital_id (str): Hospital identifier
            timestamp (str): Optional timestamp (auto-generated if not provided)
        
        Returns:
            Dict: Watermark data with hash
        """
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
        """
        Convert string to binary array
        
        Args:
            text (str): Text to convert
        
        Returns:
            np.ndarray: Binary representation
        """
        binary = ''.join(format(ord(c), '08b') for c in text)
        return np.array([int(bit) for bit in binary], dtype=np.float32)
    
    
    def _binary_to_string(self, binary: np.ndarray) -> str:
        """
        Convert binary array back to string
        
        Args:
            binary (np.ndarray): Binary array
        
        Returns:
            str: Converted string
        """
        binary_str = ''.join(str(int(bit)) for bit in binary)
        # Pad to make length divisible by 8
        binary_str = binary_str[:len(binary_str) - (len(binary_str) % 8)]
        
        text = ''.join(chr(int(binary_str[i:i+8], 2)) 
                      for i in range(0, len(binary_str), 8))
        return text
    
    
    def embed_watermark(self, image_path: str, patient_id: str, 
                       hospital_id: str, output_path: str) -> Tuple[bool, Dict]:
        """
        Embed invisible watermark into medical image
        
        Args:
            image_path (str): Path to input image
            patient_id (str): Patient ID
            hospital_id (str): Hospital ID
            output_path (str): Path to save watermarked image
        
        Returns:
            Tuple[bool, Dict]: (success, watermark_metadata)
        """
        try:
            # Read image
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if image is None:
                logger.error(f"Failed to read image: {image_path}")
                return False, {}
            
            # Convert to float
            image = image.astype(np.float32)
            
            # Create watermark data
            watermark_data = self._create_watermark_data(patient_id, hospital_id)
            logger.info(f"Created watermark: {watermark_data}")
            
            # Convert metadata to JSON string
            metadata_json = json.dumps(watermark_data)
            if len(metadata_json) > self.max_metadata_length:
                logger.warning("Metadata too long, truncating...")
                metadata_json = metadata_json[:self.max_metadata_length]
            
            # Convert metadata to binary
            watermark_binary = self._string_to_binary(metadata_json)
            
            # Normalize watermark binary to [-1, 1]
            watermark_binary = 2 * watermark_binary - 1
            
            # Apply 2D DWT
            coeffs = pywt.dwt2(image, self.wavelet)
            cA, (cH, cV, cD) = coeffs
            
            # Embed watermark in diagonal coefficients (least visible)
            # Repeat watermark to cover all coefficients
            watermark_repeated = np.tile(watermark_binary, 
                                        int(np.ceil(cD.size / len(watermark_binary))))
            watermark_repeated = watermark_repeated[:cD.size].reshape(cD.shape)
            
            # Add watermark with strength
            cD_watermarked = cD + self.strength * watermark_repeated
            
            # Reconstruct image
            coeffs_watermarked = (cA, (cH, cV, cD_watermarked))
            watermarked_image = pywt.idwt2(coeffs_watermarked, self.wavelet)
            
            # Clip to valid range and convert back to uint8
            watermarked_image = np.clip(watermarked_image, 0, 255)
            watermarked_image = watermarked_image.astype(np.uint8)
            
            # Save watermarked image
            cv2.imwrite(output_path, watermarked_image)
            logger.info(f"Watermarked image saved to: {output_path}")
            
            return True, watermark_data
        
        except Exception as e:
            logger.error(f"Error embedding watermark: {str(e)}")
            return False, {}
    
    
    def extract_watermark(self, image_path: str) -> Tuple[bool, Optional[Dict]]:
        """
        Extract watermark from watermarked image
        
        Args:
            image_path (str): Path to watermarked image
        
        Returns:
            Tuple[bool, Dict]: (success, watermark_data)
        """
        try:
            # Read watermarked image
            watermarked_image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if watermarked_image is None:
                logger.error(f"Failed to read image: {image_path}")
                return False, None
            
            # Convert to float
            watermarked_image = watermarked_image.astype(np.float32)
            
            # Apply 2D DWT
            coeffs = pywt.dwt2(watermarked_image, self.wavelet)
            cA, (cH, cV, cD) = coeffs
            
            # Extract watermark from diagonal coefficients
            watermark_extracted = cD.flatten()
            
            # Normalize
            watermark_extracted = (watermark_extracted > 0).astype(float)
            
            # Convert binary back to string
            metadata_json = self._binary_to_string(watermark_extracted)
            
            # Parse JSON
            watermark_data = json.loads(metadata_json)
            logger.info(f"Extracted watermark: {watermark_data}")
            
            return True, watermark_data
        
        except Exception as e:
            logger.error(f"Error extracting watermark: {str(e)}")
            return False, None
    
    
    def verify_watermark_integrity(self, watermark_data: Dict) -> Tuple[bool, str]:
        """
        Verify watermark hasn't been tampered with
        
        Args:
            watermark_data (Dict): Watermark metadata
        
        Returns:
            Tuple[bool, str]: (is_valid, message)
        """
        try:
            # Extract hash from watermark
            original_hash = watermark_data.get('hash')
            
            # Create data copy without hash
            data_copy = {k: v for k, v in watermark_data.items() if k != 'hash'}
            
            # Recalculate hash
            data_str = json.dumps(data_copy, sort_keys=True)
            recalculated_hash = hashlib.sha256(data_str.encode()).hexdigest()[:16]
            
            # Compare hashes
            if original_hash == recalculated_hash:
                return True, "✓ Watermark integrity verified - No tampering detected"
            else:
                return False, "✗ ALERT: Watermark tampered or corrupted!"
        
        except Exception as e:
            logger.error(f"Error verifying watermark: {str(e)}")
            return False, f"Error: {str(e)}"
    
    
    def get_watermark_info(self, image_path: str) -> Dict:
        """
        Get watermark information from image
        
        Args:
            image_path (str): Path to watermarked image
        
        Returns:
            Dict: Complete watermark information with verification status
        """
        success, watermark_data = self.extract_watermark(image_path)
        
        if not success or watermark_data is None:
            return {
                'success': False,
                'message': 'Failed to extract watermark',
                'data': None
            }
        
        # Verify integrity
        is_valid, verification_message = self.verify_watermark_integrity(watermark_data)
        
        return {
            'success': True,
            'watermark_data': watermark_data,
            'integrity_valid': is_valid,
            'integrity_message': verification_message,
            'patient_id': watermark_data.get('patient_id'),
            'hospital_id': watermark_data.get('hospital_id'),
            'timestamp': watermark_data.get('timestamp')
        }
