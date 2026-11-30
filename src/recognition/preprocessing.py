"""
Image preprocessing module for vehicle classification.

This module provides preprocessing functions for the Pattern Recognition component:
- Image loading and validation
- Resizing to 100x100 pixels
- Normalization to [0.0, 1.0] range
- BGR to HSV color space conversion
- Data augmentation (brightness, rotation, flip)
- Batch preprocessing pipeline

All preprocessing follows the specifications in PROJECT_MASTER_GUIDE.md and
DATASET_NOTES.md to ensure consistency with the trained model.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Union, List, Tuple, Optional


def load_image(image_path: Union[str, Path]) -> np.ndarray:
    """
    Load an image from disk with validation.

    Args:
        image_path: Path to the image file

    Returns:
        numpy.ndarray: Image in BGR format (OpenCV default)

    Raises:
        FileNotFoundError: If image file does not exist
        ValueError: If image cannot be loaded or is invalid
    """
    path = Path(image_path)

    if not path.exists():
        raise FileNotFoundError(f"Image file not found: {image_path}")

    if not path.is_file():
        raise ValueError(f"Path is not a file: {image_path}")

    # Load image in BGR format
    image = cv2.imread(str(path))

    if image is None:
        raise ValueError(f"Failed to load image: {image_path}")

    if image.size == 0:
        raise ValueError(f"Image is empty: {image_path}")

    return image


def resize_image(image: np.ndarray, target_size: Tuple[int, int] = (100, 100)) -> np.ndarray:
    """
    Resize image to target dimensions.

    Args:
        image: Input image (BGR format)
        target_size: Target (width, height) in pixels. Default: (100, 100)

    Returns:
        numpy.ndarray: Resized image

    Raises:
        ValueError: If image is invalid
    """
    if image is None or image.size == 0:
        raise ValueError("Invalid image: cannot resize empty image")

    # Use INTER_AREA for downsampling (best for shrinking)
    resized = cv2.resize(image, target_size, interpolation=cv2.INTER_AREA)

    return resized


def normalize_image(image: np.ndarray) -> np.ndarray:
    """
    Normalize image pixel values from [0, 255] to [0.0, 1.0].

    Args:
        image: Input image with uint8 values [0, 255]

    Returns:
        numpy.ndarray: Normalized image with float32 values [0.0, 1.0]

    Raises:
        ValueError: If image is invalid
    """
    if image is None or image.size == 0:
        raise ValueError("Invalid image: cannot normalize empty image")

    # Convert to float32 and scale to [0.0, 1.0]
    normalized = image.astype(np.float32) / 255.0

    return normalized


def to_hsv(image: np.ndarray) -> np.ndarray:
    """
    Convert image from BGR to HSV color space.

    Args:
        image: Input image in BGR format

    Returns:
        numpy.ndarray: Image in HSV format

    Raises:
        ValueError: If image is invalid or conversion fails
    """
    if image is None or image.size == 0:
        raise ValueError("Invalid image: cannot convert empty image")

    if len(image.shape) != 3 or image.shape[2] != 3:
        raise ValueError(f"Image must have 3 channels (BGR), got shape: {image.shape}")

    # Convert BGR to HSV
    hsv_image = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    return hsv_image


def augment_brightness(image: np.ndarray, factor_range: Tuple[float, float] = (0.8, 1.2)) -> np.ndarray:
    """
    Augment image brightness by random factor.

    Args:
        image: Input image (BGR format)
        factor_range: (min, max) brightness multiplier. Default: (0.8, 1.2) = ±20%

    Returns:
        numpy.ndarray: Brightness-adjusted image
    """
    factor = np.random.uniform(factor_range[0], factor_range[1])

    # Convert to HSV, adjust V channel, convert back
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] * factor, 0, 255)

    augmented = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)

    return augmented


def augment_rotation(image: np.ndarray, angle_range: Tuple[float, float] = (-5, 5)) -> np.ndarray:
    """
    Augment image with random rotation.

    Args:
        image: Input image (BGR format)
        angle_range: (min, max) rotation angle in degrees. Default: (-5, 5) = ±5°

    Returns:
        numpy.ndarray: Rotated image
    """
    angle = np.random.uniform(angle_range[0], angle_range[1])

    # Get image center
    h, w = image.shape[:2]
    center = (w / 2, h / 2)

    # Rotation matrix
    rotation_matrix = cv2.getRotationMatrix2D(center, angle, scale=1.0)

    # Apply rotation
    augmented = cv2.warpAffine(image, rotation_matrix, (w, h))

    return augmented


def augment_flip(image: np.ndarray, probability: float = 0.5) -> np.ndarray:
    """
    Augment image with random horizontal flip.

    Args:
        image: Input image (BGR format)
        probability: Probability of flipping. Default: 0.5 (50% chance)

    Returns:
        numpy.ndarray: Original or flipped image
    """
    if np.random.random() < probability:
        augmented = cv2.flip(image, 1)  # 1 = horizontal flip
        return augmented

    return image.copy()


def augment_image(image: np.ndarray) -> np.ndarray:
    """
    Apply full augmentation pipeline to image.

    Applies:
    - Brightness adjustment: ±20%
    - Rotation: ±5°
    - Horizontal flip: 50% probability

    Args:
        image: Input image (BGR format)

    Returns:
        numpy.ndarray: Augmented image
    """
    augmented = image.copy()

    # Apply augmentations in sequence
    augmented = augment_brightness(augmented)
    augmented = augment_rotation(augmented)
    augmented = augment_flip(augmented)

    return augmented


def create_augmented_batch(images: List[np.ndarray], n_augment: int = 2) -> List[np.ndarray]:
    """
    Create augmented batch from input images.

    For each input image, generates n_augment augmented variants.

    Args:
        images: List of input images (BGR format)
        n_augment: Number of augmented variants per image. Default: 2

    Returns:
        list: Original images + augmented variants
    """
    augmented_batch = []

    for img in images:
        # Add original
        augmented_batch.append(img)

        # Add augmented variants
        for _ in range(n_augment):
            augmented_batch.append(augment_image(img))

    return augmented_batch


def preprocess_single(image_path: Union[str, Path],
                      augment: bool = False,
                      n_augment: int = 2) -> Union[np.ndarray, List[np.ndarray]]:
    """
    Complete preprocessing pipeline for a single image.

    Pipeline:
    1. Load image
    2. Resize to 100x100
    3. Normalize to [0.0, 1.0]
    4. Optionally augment

    Args:
        image_path: Path to image file
        augment: Whether to generate augmented variants. Default: False
        n_augment: Number of augmented variants if augment=True. Default: 2

    Returns:
        If augment=False: Single preprocessed image (100x100x3, float32)
        If augment=True: List of [original + n_augment variants]
    """
    # Load and preprocess
    image = load_image(image_path)
    image = resize_image(image)
    image = normalize_image(image)

    if not augment:
        return image

    # Denormalize for augmentation (augmentation works on uint8)
    image_uint8 = (image * 255).astype(np.uint8)

    # Create augmented batch
    augmented_batch = create_augmented_batch([image_uint8], n_augment)

    # Normalize all variants
    normalized_batch = [normalize_image(img) for img in augmented_batch]

    return normalized_batch


def preprocess_batch(image_paths: List[Union[str, Path]],
                     augment: bool = False,
                     n_augment: int = 2) -> np.ndarray:
    """
    Complete preprocessing pipeline for a batch of images.

    Pipeline for each image:
    1. Load image
    2. Resize to 100x100
    3. Normalize to [0.0, 1.0]
    4. Optionally augment

    Args:
        image_paths: List of image file paths
        augment: Whether to generate augmented variants. Default: False
        n_augment: Number of augmented variants per image if augment=True. Default: 2

    Returns:
        numpy.ndarray: Preprocessed images, shape (N, 100, 100, 3), dtype float32
                       If augment=True: N = len(image_paths) * (1 + n_augment)
                       If augment=False: N = len(image_paths)
    """
    all_images = []

    for img_path in image_paths:
        result = preprocess_single(img_path, augment, n_augment)

        if isinstance(result, list):
            all_images.extend(result)
        else:
            all_images.append(result)

    # Stack into single array
    batch = np.array(all_images, dtype=np.float32)

    return batch
