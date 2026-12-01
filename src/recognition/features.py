"""
Feature extraction module for vehicle classification.

Public API:
- extract_color_histogram(hsv_image, bins) -> np.ndarray (512,)
- detect_spoiler(image) -> float
- detect_roof_openness(image) -> float
- detect_nose_pointedness(image) -> float
- compute_shape_metrics(image) -> dict
- extract_features(image_path) -> np.ndarray (518,)
- extract_features_batch(image_paths) -> np.ndarray (N, 518)

Design notes (see docs/DATASET_NOTES.md):
- The synthetic dataset renders cars on a dark gray background (45, 48, 55).
- SPORT cars have a black vertical spoiler bar at the rear (left side of image,
  since the car faces right) and an open (dark) roof.
- SUV cars have a flat (non-pointed) nose; SEDAN and SPORT have pointed noses.
Shape features operate on the body mask (pixels differing from the background),
so they measure actual geometry rather than paint color.
"""

import cv2
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Union

from src.recognition.preprocessing import load_image, resize_image, to_hsv

# Background color used by the dataset generator (BGR order as read by OpenCV)
BG_COLOR = np.array([55, 48, 45], dtype=np.int16)
# Distance from background color above which a pixel counts as "body"
BG_THRESHOLD = 30


def _body_mask(image: np.ndarray) -> np.ndarray:
    """Binary mask of pixels that differ from the background color.

    Args:
        image: BGR uint8 image (100x100)

    Returns:
        np.ndarray: uint8 mask (255 = body, 0 = background)
    """
    diff = np.abs(image.astype(np.int16) - BG_COLOR).sum(axis=2)
    return (diff > BG_THRESHOLD).astype(np.uint8) * 255


def extract_color_histogram(hsv_image: np.ndarray,
                            bins: Tuple[int, int, int] = (8, 8, 8)) -> np.ndarray:
    """
    Compute a normalized 3D HSV color histogram.

    Args:
        hsv_image: Image in HSV format (uint8, OpenCV ranges:
                   H [0,180], S [0,255], V [0,255])
        bins: Histogram bins per channel. Default: (8, 8, 8)

    Returns:
        np.ndarray: Flattened, L1-normalized histogram (512 dims for 8x8x8)
    """
    if hsv_image is None or hsv_image.size == 0:
        raise ValueError("Invalid image: cannot compute histogram")

    if len(hsv_image.shape) != 3 or hsv_image.shape[2] != 3:
        raise ValueError(f"Expected 3-channel image, got shape: {hsv_image.shape}")

    if hsv_image.dtype != np.uint8:
        # Scale float [0,1] input back to uint8 HSV ranges
        hsv = np.clip(hsv_image, 0, 1)
        hsv_u8 = np.zeros_like(hsv, dtype=np.uint8)
        hsv_u8[:, :, 0] = (hsv[:, :, 0] * 180).astype(np.uint8)
        hsv_u8[:, :, 1] = (hsv[:, :, 1] * 255).astype(np.uint8)
        hsv_u8[:, :, 2] = (hsv[:, :, 2] * 255).astype(np.uint8)
    else:
        hsv_u8 = hsv_image

    hist = cv2.calcHist([hsv_u8], [0, 1, 2], None,
                        list(bins), [0, 180, 0, 256, 0, 256])
    hist = hist.flatten().astype(np.float32)

    # Normalize to unit L1 norm (sums to 1.0)
    total = hist.sum()
    if total > 0:
        hist = hist / total

    return hist


def detect_spoiler(image: np.ndarray) -> float:
    """
    Detect spoiler presence: a near-black vertical bar at the rear of the
    car, taller than the body itself.

    The spoiler is drawn at the rear (left side of the image, car faces
    right) as a 6px-wide bar spanning above and below the body outline.

    Args:
        image: BGR uint8 image (100x100)

    Returns:
        float: Confidence score in [0, 1]. High for cars with a spoiler
               (the SPORT category types).
    """
    mask = _body_mask(image)
    brightness = image.astype(np.int16).sum(axis=2) / 3.0

    col_sums = (mask > 0).sum(axis=0)
    body_cols = np.where(col_sums > 0)[0]
    if len(body_cols) == 0:
        return 0.0

    rear_x = int(body_cols.min())
    rear_end = min(rear_x + 10, image.shape[1])

    # Dark rows (near-black, brightness < 45) in the rear strip
    brightness = image.astype(np.int16).sum(axis=2) / 3.0
    dark_col = (brightness[:, rear_x:rear_end] < 45).sum(axis=0)
    if dark_col.size == 0 or dark_col.max() == 0:
        return 0.0
    spoiler_rows = int(dark_col.max())

    # Body height at a middle column (the spoiler column itself extends
    # beyond the body outline, so it must not be used as the reference)
    mid_x = int((body_cols.min() + body_cols.max()) // 2)
    body_height = int(col_sums[mid_x])
    if body_height <= 0:
        return 0.0

    # The spoiler bar (32px) is taller than the body (~28-30px): its dark
    # rows exceed the body height. A plain rear (dark glass/wheels) never
    # reaches the mid-body height. Ratio > ~1.0 = spoiler.
    ratio = spoiler_rows / body_height
    score = (ratio - 0.95) / 0.15
    return float(np.clip(score, 0.0, 1.0))


def detect_roof_openness(image: np.ndarray) -> float:
    """
    Detect open (convertible) roof: dark interior where a closed roof is light.

    Closed roofs are light blue (210, 230, 255); open roofs are near-black
    (30, 30, 30). We compare the mean brightness of the central roof region.

    Args:
        image: BGR uint8 image (100x100)

    Returns:
        float: Openness score in [0, 1]. High for SPORT (open), low for
               SEDAN/SUV (closed).
    """
    mask = _body_mask(image)

    # Interior region: central window (roof rect is roughly x 40..64, y 41..59)
    # Use the inner region of the body bounding box for robustness
    rows = np.where((mask > 0).sum(axis=1) > 0)[0]
    cols = np.where((mask > 0).sum(axis=0) > 0)[0]
    if len(rows) == 0 or len(cols) == 0:
        return 0.0

    r0, r1 = rows.min(), rows.max()
    c0, c1 = cols.min(), cols.max()
    # Central 30% x 30% of the body
    rh = (r1 - r0)
    cw = (c1 - c0)
    y0 = r0 + int(rh * 0.35)
    y1 = r0 + int(rh * 0.65)
    x0 = c0 + int(cw * 0.35)
    x1 = c0 + int(cw * 0.65)

    region = image[y0:y1, x0:x1].astype(np.float32)
    if region.size == 0:
        return 0.0

    mean_brightness = float(region.mean())
    # Closed roof is bright (~230); open roof is dark (~30).
    # Map [30, 230] -> [1, 0]
    score = (230.0 - mean_brightness) / (230.0 - 30.0)
    return float(np.clip(score, 0.0, 1.0))


def detect_nose_pointedness(image: np.ndarray) -> float:
    """
    Detect pointed vs flat nose: how much the body tapers toward the front.

    Pointed noses (SEDAN, SPORT) narrow to a triangle tip; the SUV nose is a
    flat vertical edge. We measure the decrease in body height near the front
    columns.

    Args:
        image: BGR uint8 image (100x100)

    Returns:
        float: Pointedness score in [0, 1]. High for SEDAN/SPORT, low for SUV.
    """
    mask = _body_mask(image)
    col_heights = (mask > 0).sum(axis=0)
    cols = np.where(col_heights > 0)[0]
    if len(cols) == 0:
        return 0.0

    front_x = cols.max()          # car faces right: front = max column
    rear_x = cols.min()
    body_width = front_x - rear_x
    if body_width < 5:
        return 0.0

    # Height near the front (last 20% of body) vs height at the middle
    mid_x = rear_x + body_width // 2
    mid_height = col_heights[mid_x]

    front_region = col_heights[front_x - max(2, body_width // 10):front_x + 1]
    front_height = front_region.max()

    if mid_height == 0:
        return 0.0

    taper = (mid_height - front_height) / mid_height
    # taper > 0 means body narrows toward the nose (pointed)
    # taper ~ 0 means flat vertical edge (SUV)
    return float(np.clip(taper, 0.0, 1.0))


def compute_shape_metrics(image: np.ndarray) -> Dict[str, float]:
    """
    Compute geometric shape metrics of the car body.

    Args:
        image: BGR uint8 image (100x100)

    Returns:
        dict with keys:
        - aspect_ratio: bounding box width / height
        - compactness: 4 * pi * area / perimeter^2 (1.0 for a circle)
        - extent: contour area / bounding box area
    """
    mask = _body_mask(image)

    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return {"aspect_ratio": 0.0, "compactness": 0.0, "extent": 0.0}

    # Largest contour = car body
    contour = max(contours, key=cv2.contourArea)
    area = float(cv2.contourArea(contour))
    x, y, w, h = cv2.boundingRect(contour)
    perimeter = float(cv2.arcLength(contour, True))

    aspect_ratio = w / h if h > 0 else 0.0
    compactness = (4 * np.pi * area / perimeter ** 2) if perimeter > 0 else 0.0
    extent = area / (w * h) if w * h > 0 else 0.0

    return {
        "aspect_ratio": float(aspect_ratio),
        "compactness": float(compactness),
        "extent": float(extent),
    }


def extract_features(image_path: Union[str, Path]) -> np.ndarray:
    """
    Extract the full combined feature vector for one image.

    Pipeline:
    1. Load and resize image (100x100 BGR uint8)
    2. Color: HSV histogram, 8x8x8 bins, L1-normalized (512 dims)
    3. Shape: spoiler, roof openness, nose pointedness (3 dims)
    4. Shape: aspect ratio, compactness, extent (3 dims)
    5. Concatenate -> 518 dims

    Args:
        image_path: Path to the image file

    Returns:
        np.ndarray: Feature vector of shape (518,), float32
    """
    image = load_image(image_path)
    image = resize_image(image)          # 100x100 BGR uint8

    hsv = to_hsv(image)                  # uint8 HSV

    # Color features (512 dims)
    color_hist = extract_color_histogram(hsv)

    # Shape features (6 dims)
    spoiler = detect_spoiler(image)
    roof = detect_roof_openness(image)
    nose = detect_nose_pointedness(image)
    metrics = compute_shape_metrics(image)

    # aspect_ratio is typically 1.0–3.0 for a side-view car; clamp to [0, 1]
    # by dividing by a generous max of 4.0
    aspect_normalized = float(np.clip(metrics["aspect_ratio"] / 4.0, 0.0, 1.0))

    shape_vec = np.array([
        spoiler,
        roof,
        nose,
        aspect_normalized,
        metrics["compactness"],
        metrics["extent"],
    ], dtype=np.float32)

    return np.concatenate([color_hist, shape_vec]).astype(np.float32)


def extract_features_batch(image_paths: List[Union[str, Path]]) -> np.ndarray:
    """
    Extract combined feature vectors for a list of images.

    Args:
        image_paths: List of image file paths

    Returns:
        np.ndarray: Feature matrix of shape (N, 518), float32
    """
    features = [extract_features(p) for p in image_paths]
    return np.stack(features).astype(np.float32)
