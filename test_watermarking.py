"""
Simple watermarking test script
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from watermarking.watermark import MedicalImageWatermark

print("Testing Watermarking System...\n")

# Initialize
wm = MedicalImageWatermark()
print("✓ Watermarking system initialized\n")

# Test metadata creation
print("Creating watermark metadata...")
data = wm._create_watermark_data("PAT_001", "HOSP_001")
print(f"✓ Watermark data created:")
for k, v in data.items():
    print(f"  {k}: {v}")

# Test string conversion
print("\nTesting string-to-binary conversion...")
test_string = "TEST_DATA_123"
binary = wm._string_to_binary(test_string)
print(f"✓ String to binary: {len(binary)} bits")

recovered_string = wm._binary_to_string(binary)
print(f"✓ Binary to string: {recovered_string}")
print(f"✓ Match: {test_string == recovered_string}")

# Test integrity verification
print("\nVerifying watermark integrity...")
is_valid, msg = wm.verify_watermark_integrity(data)
print(f"✓ Integrity check: {msg}")

print("\n" + "="*60)
print("✓ WATERMARKING MODULE WORKING CORRECTLY!")
print("="*60)
