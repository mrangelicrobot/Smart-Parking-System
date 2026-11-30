# Dataset Strategy for Pattern Recognition Module

## Overview
This document describes the synthetic dataset generation strategy for the vehicle classification task (SEDAN, SUV, SPORT) in the Smart Parking Management System.

## Generation Approach

### Tool
- **Script**: `LAST CAR CG.py` (Pygame-based geometric renderer)
- **Mode**: Headless rendering using `pygame.Surface` (no display required)
- **Output**: PNG images, 100×100 pixels

### Dataset Structure
```
data/raw_dataset/
├── SEDAN/     (50 images)
├── SUV/       (50 images)
└── SPORT/     (50 images)
```
**Total**: 150 images (50 per class)

### Category Mapping Logic
The generator defines 6 source car types that map to 3 target categories:

| Source Type | Target Category | Rationale |
|-------------|-----------------|-----------|
| `SEDAN` | `SEDAN` | Base sedan |
| `SUV` | `SUV` | Base SUV |
| `SPORT` | `SPORT` | Base sport |
| `HYBRID_SPORT_SEDAN` | `SPORT` | Sport-dominant hybrid → SPORT |
| `HYBRID_SUV_SEDAN` | `SUV` | SUV-dominant hybrid → SUV |
| `HYBRID_SUV_SPORT` | `SPORT` | Sport-dominant hybrid → SPORT |

**Generation**: For each target category, the script instantiates the corresponding base type (SEDAN→"SEDAN", SUV→"SUV", SPORT→"SPORT") to ensure clean class separation.

## Visual Features (Shape Descriptors)

Each car type has deterministic geometric properties:

| Feature | SEDAN | SUV | SPORT |
|---------|-------|-----|-------|
| **Body Shape** | Pointed nose | Flat nose | Pointed nose |
| **Roof** | Closed | Closed | Open (convertible) |
| **Spoiler** | No | No | Yes |
| **Color** | Random RGB (40-245) | Random RGB (40-245) | Random RGB (40-245) |

### Feature Rationale for Classification
- **Spoiler presence** → Strong indicator for `SPORT`
- **Open roof** → Strong indicator for `SPORT` (convertible style)
- **Pointed nose** → Present in `SEDAN` and `SPORT`, absent in `SUV` → helps distinguish SUV
- **Body proportions** → SUV has wider, boxier body; SPORT/SEDAN more streamlined

## Background & Rendering Details
- **Background color**: Dark gray (45, 48, 55) — simulates night/parking garage
- **Car body**: Filled polygon with 2px dark outline
- **Roof**: Light blue when closed (210, 230, 255), dark when open (30, 30, 30)
- **Spoiler**: Black rectangle at rear (SPORT only)
- **Wheels**: 4 dark rectangles (15, 15, 15)

## Preprocessing Requirements
For the recognition pipeline (`src/recognition/preprocessing.py`):
1. **Resize**: All images already 100×100, but normalize to consistent size if needed
2. **Normalize**: Pixel values to [0, 1] range
3. **Color space**: Consider HSV for color histogram robustness
4. **Augmentation**: Optional — rotation, brightness variation for training robustness

## Feature Extraction Strategy (`src/recognition/features.py`)
1. **Color Histogram**: HSV histogram (e.g., 8×8×8 bins) — captures body color distribution
2. **Shape Features**:
   - Spoiler detection (vertical edge at rear)
   - Roof openness (interior pixel analysis)
   - Nose pointedness (contour analysis at front)
   - Aspect ratio / compactness metrics
3. **Combined Feature Vector**: Concatenate color + shape features for classifier

## Classifier Choice (`src/recognition/train_model.py`)
- **Primary**: Decision Tree or K-Nearest Neighbors (Scikit-learn)
- **Rationale**: Small dataset (150 samples), interpretable, fast inference
- **Validation**: Stratified k-fold cross-validation (k=5)
- **Metrics**: Accuracy, Precision, Recall, F1-score per class, Confusion Matrix

## Model Persistence
- **Format**: `joblib` (preferred) or `pickle` — **NOT H5/HDF5**
- **Location**: `models/vehicle_classifier.joblib`

## Version
- Generated: 2026-11-30
- Script version: `LAST CAR CG.py` as committed
- Image count: 50 per class (150 total)