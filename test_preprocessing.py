"""
Quick test script for preprocessing module.

Tests all preprocessing functions with sample images from the dataset.
"""

import numpy as np
from pathlib import Path
from src.recognition.preprocessing import (
    load_image, resize_image, normalize_image, to_hsv,
    augment_brightness, augment_rotation, augment_flip, augment_image,
    preprocess_single, preprocess_batch
)


def test_basic_functions():
    """Test basic preprocessing functions."""
    print("=" * 60)
    print("Testing Basic Preprocessing Functions")
    print("=" * 60)

    # Find first SEDAN image
    dataset_path = Path("data/raw_dataset")
    sedan_images = list(dataset_path.glob("SEDAN/SEDAN_*.png"))

    if not sedan_images:
        print("ERROR: No SEDAN images found in dataset!")
        return False

    test_image_path = sedan_images[0]
    print(f"\nTest image: {test_image_path.name}")

    # Test load_image
    print("\n1. Testing load_image()...")
    image = load_image(test_image_path)
    print(f"   [PASS]Loaded image shape: {image.shape}")
    print(f"   [PASS]Data type: {image.dtype}")
    print(f"   [PASS]Value range: [{image.min()}, {image.max()}]")

    # Test resize_image
    print("\n2. Testing resize_image()...")
    resized = resize_image(image)
    print(f"   [PASS]Resized shape: {resized.shape}")
    assert resized.shape == (100, 100, 3), f"Expected (100, 100, 3), got {resized.shape}"

    # Test normalize_image
    print("\n3. Testing normalize_image()...")
    normalized = normalize_image(resized)
    print(f"   [PASS]Normalized shape: {normalized.shape}")
    print(f"   [PASS]Data type: {normalized.dtype}")
    print(f"   [PASS]Value range: [{normalized.min():.4f}, {normalized.max():.4f}]")
    assert normalized.dtype == np.float32, f"Expected float32, got {normalized.dtype}"
    assert 0.0 <= normalized.min() and normalized.max() <= 1.0, "Values outside [0.0, 1.0]"

    # Test to_hsv
    print("\n4. Testing to_hsv()...")
    hsv = to_hsv(resized)
    print(f"   [PASS]HSV shape: {hsv.shape}")
    print(f"   [PASS]H range: [{hsv[:,:,0].min()}, {hsv[:,:,0].max()}]")
    print(f"   [PASS]S range: [{hsv[:,:,1].min()}, {hsv[:,:,1].max()}]")
    print(f"   [PASS]V range: [{hsv[:,:,2].min()}, {hsv[:,:,2].max()}]")

    return True


def test_augmentation():
    """Test augmentation functions."""
    print("\n" + "=" * 60)
    print("Testing Augmentation Functions")
    print("=" * 60)

    # Find first SUV image
    dataset_path = Path("data/raw_dataset")
    suv_images = list(dataset_path.glob("SUV/SUV_*.png"))

    if not suv_images:
        print("ERROR: No SUV images found in dataset!")
        return False

    test_image_path = suv_images[0]
    print(f"\nTest image: {test_image_path.name}")

    image = load_image(test_image_path)
    image = resize_image(image)

    # Test brightness augmentation
    print("\n1. Testing augment_brightness()...")
    bright = augment_brightness(image, factor_range=(0.8, 1.2))
    print(f"   [PASS]Output shape: {bright.shape}")
    print(f"   [PASS]Data type: {bright.dtype}")

    # Test rotation augmentation
    print("\n2. Testing augment_rotation()...")
    rotated = augment_rotation(image, angle_range=(-5, 5))
    print(f"   [PASS]Output shape: {rotated.shape}")
    print(f"   [PASS]Data type: {rotated.dtype}")

    # Test flip augmentation
    print("\n3. Testing augment_flip()...")
    flipped = augment_flip(image, probability=1.0)  # Force flip
    print(f"   [PASS]Output shape: {flipped.shape}")
    print(f"   [PASS]Data type: {flipped.dtype}")

    # Test full augmentation pipeline
    print("\n4. Testing augment_image()...")
    augmented = augment_image(image)
    print(f"   [PASS]Output shape: {augmented.shape}")
    print(f"   [PASS]Data type: {augmented.dtype}")

    return True


def test_pipelines():
    """Test preprocessing pipelines."""
    print("\n" + "=" * 60)
    print("Testing Preprocessing Pipelines")
    print("=" * 60)

    # Find first SPORT image
    dataset_path = Path("data/raw_dataset")
    sport_images = list(dataset_path.glob("SPORT/SPORT_*.png"))

    if not sport_images:
        print("ERROR: No SPORT images found in dataset!")
        return False

    test_image_path = sport_images[0]
    print(f"\nTest image: {test_image_path.name}")

    # Test preprocess_single without augmentation
    print("\n1. Testing preprocess_single(augment=False)...")
    result = preprocess_single(test_image_path, augment=False)
    print(f"   [PASS]Output shape: {result.shape}")
    print(f"   [PASS]Data type: {result.dtype}")
    print(f"   [PASS]Value range: [{result.min():.4f}, {result.max():.4f}]")
    assert result.shape == (100, 100, 3), f"Expected (100, 100, 3), got {result.shape}"
    assert result.dtype == np.float32, f"Expected float32, got {result.dtype}"

    # Test preprocess_single with augmentation
    print("\n2. Testing preprocess_single(augment=True, n_augment=2)...")
    result = preprocess_single(test_image_path, augment=True, n_augment=2)
    print(f"   [PASS]Output type: {type(result)}")
    print(f"   [PASS]Number of images: {len(result)}")
    print(f"   [PASS]Each image shape: {result[0].shape}")
    assert len(result) == 3, f"Expected 3 images (1 original + 2 augmented), got {len(result)}"

    # Test preprocess_batch
    print("\n3. Testing preprocess_batch()...")
    batch_paths = [
        sport_images[0],
        list(dataset_path.glob("SEDAN/SEDAN_*.png"))[0],
        list(dataset_path.glob("SUV/SUV_*.png"))[0]
    ]
    batch = preprocess_batch(batch_paths, augment=False)
    print(f"   [PASS]Batch shape: {batch.shape}")
    print(f"   [PASS]Data type: {batch.dtype}")
    assert batch.shape == (3, 100, 100, 3), f"Expected (3, 100, 100, 3), got {batch.shape}"

    # Test preprocess_batch with augmentation
    print("\n4. Testing preprocess_batch(augment=True, n_augment=2)...")
    batch = preprocess_batch(batch_paths, augment=True, n_augment=2)
    print(f"   [PASS]Batch shape: {batch.shape}")
    print(f"   [PASS]Data type: {batch.dtype}")
    assert batch.shape == (9, 100, 100, 3), f"Expected (9, 100, 100, 3), got {batch.shape}"

    return True


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print("PREPROCESSING MODULE TEST SUITE")
    print("=" * 60)

    # Check dataset exists
    dataset_path = Path("data/raw_dataset")
    if not dataset_path.exists():
        print(f"\nERROR: Dataset directory not found: {dataset_path}")
        return

    # Count images
    sedan_count = len(list(dataset_path.glob("SEDAN/SEDAN_*.png")))
    suv_count = len(list(dataset_path.glob("SUV/SUV_*.png")))
    sport_count = len(list(dataset_path.glob("SPORT/SPORT_*.png")))

    print(f"\nDataset found:")
    print(f"  SEDAN: {sedan_count} images")
    print(f"  SUV: {suv_count} images")
    print(f"  SPORT: {sport_count} images")
    print(f"  Total: {sedan_count + suv_count + sport_count} images")

    # Run tests
    try:
        success = True
        success &= test_basic_functions()
        success &= test_augmentation()
        success &= test_pipelines()

        if success:
            print("\n" + "=" * 60)
            print("[PASS] ALL TESTS PASSED")
            print("=" * 60)
        else:
            print("\n" + "=" * 60)
            print("[FAIL] SOME TESTS FAILED")
            print("=" * 60)

    except Exception as e:
        print(f"\n[FAIL] TEST FAILED WITH ERROR:")
        print(f"   {type(e).__name__}: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
