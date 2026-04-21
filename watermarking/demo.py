"""
Test & Demo script for Medical Image Watermarking
"""

import os
import sys
from pathlib import Path
from watermark import MedicalImageWatermark

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))


def demo_watermarking():
    """
    Demonstrate watermarking functionality
    """
    print("="*70)
    print("MEDICAL IMAGE WATERMARKING - DEMO")
    print("="*70)
    
    # Initialize watermarking system
    watermark_system = MedicalImageWatermark(wavelet='db4', strength=0.5)
    print("\n✓ Watermarking system initialized")
    print(f"  - Wavelet: db4")
    print(f"  - Strength: 0.5")
    
    # Create sample image path (using chest X-ray from dataset)
    base_path = Path(__file__).parent.parent
    sample_image = base_path / "dataset" / "chest_xray" / "train" / "NORMAL"
    
    # Get first available image
    image_files = list(sample_image.glob("*.jpeg")) + list(sample_image.glob("*.jpg")) + list(sample_image.glob("*.png"))
    
    if not image_files:
        print("\n✗ No images found in dataset")
        print(f"  Searched in: {sample_image}")
        return
    
    input_image = str(image_files[0])
    print(f"\n✓ Found test image: {image_files[0].name}")
    
    # Define output paths
    output_dir = base_path / "watermarking" / "outputs"
    output_dir.mkdir(exist_ok=True)
    
    watermarked_image = str(output_dir / "watermarked_image.jpg")
    
    # Watermark metadata
    patient_id = "PAT_001234"
    hospital_id = "HOSP_XYZ"
    
    print("\n" + "="*70)
    print("STEP 1: EMBEDDING WATERMARK")
    print("="*70)
    print(f"\nEmbedding watermark with:")
    print(f"  - Patient ID: {patient_id}")
    print(f"  - Hospital ID: {hospital_id}")
    print(f"  - Timestamp: Auto-generated")
    
    success, watermark_data = watermark_system.embed_watermark(
        input_image, 
        patient_id, 
        hospital_id, 
        watermarked_image
    )
    
    if success:
        print(f"\n✓ Watermark embedded successfully!")
        print(f"\nWatermark Data:")
        for key, value in watermark_data.items():
            print(f"  - {key}: {value}")
    else:
        print("\n✗ Failed to embed watermark")
        return
    
    print("\n" + "="*70)
    print("STEP 2: EXTRACTING WATERMARK")
    print("="*70)
    print(f"\nExtracting watermark from: {Path(watermarked_image).name}")
    
    success, extracted_data = watermark_system.extract_watermark(watermarked_image)
    
    if success:
        print(f"\n✓ Watermark extracted successfully!")
        print(f"\nExtracted Data:")
        for key, value in extracted_data.items():
            print(f"  - {key}: {value}")
    else:
        print("\n✗ Failed to extract watermark")
        return
    
    print("\n" + "="*70)
    print("STEP 3: VERIFYING INTEGRITY")
    print("="*70)
    
    is_valid, message = watermark_system.verify_watermark_integrity(extracted_data)
    print(f"\n{message}")
    
    print("\n" + "="*70)
    print("STEP 4: GET COMPLETE WATERMARK INFO")
    print("="*70)
    
    info = watermark_system.get_watermark_info(watermarked_image)
    
    if info['success']:
        print(f"\n✓ Watermark Information Retrieved:")
        print(f"  - Patient ID: {info['patient_id']}")
        print(f"  - Hospital ID: {info['hospital_id']}")
        print(f"  - Timestamp: {info['timestamp']}")
        print(f"  - Integrity Valid: {info['integrity_valid']}")
        print(f"  - Message: {info['integrity_message']}")
    
    print("\n" + "="*70)
    print("COMPARISON: ORIGINAL vs WATERMARKED")
    print("="*70)
    
    import cv2
    original = cv2.imread(input_image, cv2.IMREAD_GRAYSCALE)
    watermarked = cv2.imread(watermarked_image, cv2.IMREAD_GRAYSCALE)
    
    if original is not None and watermarked is not None:
        # Calculate difference
        diff = cv2.absdiff(original, watermarked)
        mean_diff = diff.mean()
        max_diff = diff.max()
        
        print(f"\nImage Statistics:")
        print(f"  - Original size: {original.shape}")
        print(f"  - Mean pixel difference: {mean_diff:.4f}")
        print(f"  - Max pixel difference: {max_diff}")
        print(f"  - Watermark barely visible: {'YES ✓' if mean_diff < 5 else 'NO ✗'}")
    
    print("\n" + "="*70)
    print("✓ WATERMARKING DEMO COMPLETE")
    print("="*70)
    print(f"\nOutput saved to: {output_dir}")
    print(f"  - Watermarked image: {Path(watermarked_image).name}")


if __name__ == "__main__":
    demo_watermarking()
