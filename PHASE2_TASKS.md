# Phase 2: Pattern Recognition Module - Implementation Task Breakdown

**Created:** 2026-11-30  
**Status:** In Progress  
**Total Tasks:** ~35 granular tasks

---

## Overview

This file breaks down Phase 2 (Implementation) into minute-level tasks for the Pattern Recognition module. Each task includes acceptance criteria and can be tracked independently.

---

## Component 1: Data Preparation - `src/recognition/preprocessing.py`

### 1.1 Create preprocessing module structure
- [x] Create `src/recognition/preprocessing.py` file
- [x] Add module docstring with purpose and public API
- [x] Import required libraries (cv2, numpy, pathlib)

### 1.2 Implement image loading and validation
- [x] Function `load_image(image_path: str) -> np.ndarray`
  - [x] Load image using OpenCV
  - [x] Validate file exists and is readable
  - [x] Handle grayscale vs color images
  - [x] Return BGR format numpy array
- [x] **Acceptance:** Loads PNG/JPG, raises clear error for invalid paths

### 1.3 Implement resize and normalization
- [x] Function `resize_image(image: np.ndarray, target_size: tuple = (100, 100)) -> np.ndarray`
  - [x] Resize to target size using INTER_AREA interpolation
  - [x] Preserve aspect ratio with padding if needed
- [x] Function `normalize_image(image: np.ndarray) -> np.ndarray`
  - [x] Convert pixel values from [0, 255] to [0.0, 1.0] float32
  - [x] Handle both uint8 and float inputs
- [x] **Acceptance:** All images normalized to 100x100x3 float32 [0,1]

### 1.4 Implement color space conversion
- [x] Function `to_hsv(image: np.ndarray) -> np.ndarray`
  - [x] Convert BGR to HSV color space
  - [x] Return HSV float32 in [0,1] range
- [x] **Acceptance:** Correct HSV conversion verified against known values

### 1.5 Implement optional augmentation (for training robustness)
- [x] Function `augment_image(image: np.ndarray) -> np.ndarray`
  - [x] Random brightness variation (±20%)
  - [x] Random rotation (±5 degrees)
  - [x] Random horizontal flip (50% chance)
- [x] Function `create_augmented_batch(images: list, n_augment: int = 2) -> list`
  - [x] Generate augmented versions for training set
- [x] **Acceptance:** Augmented images maintain label integrity

### 1.6 Implement batch preprocessing pipeline
- [x] Function `preprocess_batch(image_paths: list, augment: bool = False) -> np.ndarray`
  - [x] Load, resize, normalize, convert to HSV
  - [x] Stack into batch array (N, H, W, C)
- [x] **Acceptance:** Processes list of paths → (N, 100, 100, 3) array

---

## Component 2: Feature Extraction - `src/recognition/features.py`

### 2.1 Create features module structure
- [x] Create `src/recognition/features.py` file
- [x] Add module docstring with purpose and public API
- [x] Import required libraries (cv2, numpy, skimage.feature)

### 2.2 Implement color histogram extraction
- [x] Function `extract_color_histogram(hsv_image: np.ndarray, bins: tuple = (8, 8, 8)) -> np.ndarray`
  - [x] Compute 3D HSV histogram with specified bins
  - [x] Normalize histogram to unit L1 norm
  - [x] Flatten to 1D feature vector (512 dims for 8×8×8)
- [x] **Acceptance:** Returns (512,) vector, sums to 1.0

### 2.3 Implement spoiler detection (shape feature)
- [x] Function `detect_spoiler(image: np.ndarray) -> float`
  - [x] Analyze rear 20% of image for horizontal edge
  - [x] Use Canny edge detection + Hough line transform
  - [x] Return confidence score [0, 1]
- [x] **Acceptance:** High score for SPORT (has spoiler), low for SEDAN/SUV

### 2.4 Implement roof openness detection
- [x] Function `detect_roof_openness(image: np.ndarray) -> float`
  - [x] Analyze roof region (top 30% of car body)
  - [x] Compare interior pixel intensity (dark = open/convertible)
  - [x] Return openness score [0, 1]
- [x] **Acceptance:** High score for SPORT (convertible), low for SEDAN/SUV (closed)

### 2.5 Implement nose pointedness detection
- [x] Function `detect_nose_pointedness(image: np.ndarray) -> float`
  - [x] Find front contour of vehicle
  - [x] Compute curvature/sharpness at nose tip
  - [x] Return pointedness score [0, 1]
- [x] **Acceptance:** High for SEDAN/SPORT (pointed), low for SUV (flat)

### 2.6 Implement aspect ratio and compactness metrics
- [x] Function `compute_shape_metrics(image: np.ndarray) -> dict`
  - [x] Aspect ratio (width / height of bounding box)
  - [x] Compactness (4π × area / perimeter²)
  - [x] Extent (area / bounding box area)
  - [x] Return dict with 3 float values
- [x] **Acceptance:** Distinguishes boxy SUV from streamlined SPORT/SEDAN

### 2.7 Implement combined feature extraction
- [x] Function `extract_features(image_path: str) -> np.ndarray`
  - [x] Load and preprocess image
  - [x] Extract color histogram (512 dims)
  - [x] Extract shape features (spoiler, roof, nose, aspect, compactness, extent = 6 dims)
  - [x] Concatenate into single feature vector (518 dims)
- [x] **Acceptance:** Returns (518,) feature vector for any valid image

### 2.8 Implement batch feature extraction
- [x] Function `extract_features_batch(image_paths: list) -> np.ndarray`
  - [x] Process multiple images
  - [x] Return (N, 518) feature matrix
- [x] **Acceptance:** Processes full dataset efficiently

---

## Component 3: Model Training - `src/recognition/train_model.py`

### 3.1 Create training module structure
- [x] Create `src/recognition/train_model.py` file
- [x] Add module docstring with purpose
- [x] Import sklearn, joblib, numpy, pathlib

### 3.2 Implement dataset loading
- [x] Function `load_dataset(data_dir: str) -> tuple`
  - [x] Scan `data/raw_dataset/{SEDAN,SUV,SPORT}/` directories
  - [x] Return (image_paths, labels) where labels are 0,1,2
  - [x] Verify 50 images per class (150 total)
- [x] **Acceptance:** Loads all 150 images with correct labels

### 3.3 Implement train/test split
- [x] Function `split_data(X, y, test_size: float = 0.2, random_state: int = 42)`
  - [x] Stratified split to maintain class balance
  - [x] Return X_train, X_test, y_train, y_test
- [x] **Acceptance:** 120 train / 30 test, 40/10 per class

### 3.4 Implement classifier training (Decision Tree)
- [x] Function `train_decision_tree(X_train, y_train) -> DecisionTreeClassifier`
  - [x] Configure: max_depth=10, min_samples_split=5, random_state=42
  - [x] Fit on training data
- [x] **Acceptance:** Trained model with reasonable depth

### 3.5 Implement classifier training (K-Nearest Neighbors)
- [x] Function `train_knn(X_train, y_train) -> KNeighborsClassifier`
  - [x] Configure: n_neighbors=5, weights='distance', metric='euclidean'
  - [x] Fit on training data
- [x] **Acceptance:** Trained KNN model

### 3.6 Implement cross-validation evaluation
- [x] Function `cross_validate_model(model, X, y, cv: int = 5) -> dict`
  - [x] StratifiedKFold with 5 folds
  - [x] Compute: accuracy, precision, recall, f1 per class
  - [x] Return dict with mean ± std for each metric
- [x] **Acceptance:** CV results for both models

### 3.7 Implement test set evaluation
- [x] Function `evaluate_on_test(model, X_test, y_test) -> dict`
  - [x] Predict on test set
  - [x] Compute confusion matrix
  - [x] Per-class precision, recall, f1
  - [x] Overall accuracy
- [x] **Acceptance:** Complete metrics report

### 3.8 Implement model comparison and selection
- [x] Function `compare_models(models: dict, X_test, y_test) -> str`
  - [x] Compare DT vs KNN on test metrics
  - [x] Select best by macro F1-score
  - [x] Return best model name
- [x] **Acceptance:** Clear winner selected with justification

### 3.9 Implement model persistence
- [x] Function `save_model(model, path: str = "models/vehicle_classifier.joblib")`
  - [x] Create models/ directory if not exists
  - [x] Save with joblib.dump()
  - [x] Save metadata: model type, feature names, class mapping, CV scores
- [x] **Acceptance:** Model loads correctly, metadata preserved

### 3.10 Implement main training pipeline
- [x] Function `main()`
  - [x] Load dataset
  - [x] Extract features for all images
  - [x] Train both models
  - [x] Cross-validate both
  - [x] Evaluate on test set
  - [x] Select and save best model
  - [x] Print summary report
- [x] **Acceptance:** Running `python -m src.recognition.train_model` trains and saves model

---

## Component 4: Inference Interface - `src/recognition/predictor.py`

### 4.1 Create predictor module structure
- [x] Create `src/recognition/predictor.py` file
- [x] Add module docstring with public API
- [x] Import joblib, numpy, pathlib

### 4.2 Implement model loading
- [x] Function `load_model(model_path: str = "models/vehicle_classifier.joblib") -> dict`
  - [x] Load model and metadata
  - [x] Return dict with model, class_names, feature_info
- [x] **Acceptance:** Loads saved model with all metadata

### 4.3 Implement prediction function (core requirement)
- [x] Function `predict_vehicle(image_path: str) -> dict`
  - [x] Load and preprocess image
  - [x] Extract features
  - [x] Predict class and probabilities
  - [x] Return: `{"vehicle_type": "SEDAN|SUV|SPORT", "confidence": float, "probabilities": {"SEDAN": float, "SUV": float, "SPORT": float}}`
- [x] **Acceptance:** Matches exact contract from PROJECT_MASTER_GUIDE.md

### 4.4 Implement batch prediction
- [x] Function `predict_batch(image_paths: list) -> list`
  - [x] Process multiple images
  - [x] Return list of prediction dicts
- [x] **Acceptance:** Efficient batch processing

### 4.5 Implement error handling
- [x] Handle missing/invalid image paths gracefully
- [x] Handle corrupted images
- [x] Handle missing model file
- [x] Return structured error responses
- [x] **Acceptance:** No uncaught exceptions, clear error messages

---

## Component 5: Testing - `tests/test_recognition.py`

### 5.1 Create test file structure
- [x] Create `tests/test_recognition.py` file
- [x] Import pytest, numpy, and recognition modules
- [x] Add fixtures for test data paths

### 5.2 Test preprocessing module
- [x] Test `load_image` with valid/invalid paths
- [x] Test `resize_image` produces correct shape
- [x] Test `normalize_image` produces [0,1] range
- [x] Test `to_hsv` conversion correctness
- [x] Test `preprocess_batch` output shape

### 5.3 Test feature extraction module
- [x] Test `extract_color_histogram` returns 512-d vector summing to 1
- [x] Test `detect_spoiler` returns [0,1] score
- [x] Test `detect_roof_openness` returns [0,1] score
- [x] Test `detect_nose_pointedness` returns [0,1] score
- [x] Test `compute_shape_metrics` returns 3 metrics
- [x] Test `extract_features` returns 518-d vector
- [x] Test feature extraction on sample from each class

### 5.4 Test model training module
- [x] Test `load_dataset` returns 150 paths, balanced labels
- [x] Test `split_data` maintains stratification
- [x] Test both classifiers train without error
- [x] Test `cross_validate_model` returns expected metrics
- [x] Test `evaluate_on_test` produces confusion matrix
- [x] Test `save_model` / `load_model` round-trip

### 5.5 Test predictor module (critical)
- [x] Test `predict_vehicle` returns correct dict structure
- [x] Test `vehicle_type` is one of: SEDAN, SUV, SPORT
- [x] Test `confidence` in [0, 1]
- [x] Test `probabilities` sums to 1.0, has all 3 keys
- [x] Test predictions on sample images from each class
- [x] Test error handling for invalid inputs
- [x] Test batch prediction consistency

### 5.6 Integration test
- [x] Full pipeline: preprocess → features → predict
- [x] Verify model achieves >80% accuracy on test set
- [x] **Acceptance:** All tests pass, model meets minimum accuracy

---

## Progress Tracking

| Component | Total Tasks | Completed | In Progress | Blocked |
|-----------|-------------|-----------|-------------|---------|
| 1. Preprocessing | 12 | 12 | 0 | 0 |
| 2. Feature Extraction | 15 | 15 | 0 | 0 |
| 3. Model Training | 18 | 18 | 0 | 0 |
| 4. Predictor | 9 | 9 | 0 | 0 |
| 5. Testing | 25 | 25 | 0 | 0 |
| **Total** | **79** | **79** | **0** | **0** |

---

## Next Steps Priority Order

1. **Start with Component 1 (Preprocessing)** - Foundation for all other components
2. **Component 2 (Features)** - Depends on preprocessing
3. **Component 3 (Training)** - Depends on features, produces model
4. **Component 4 (Predictor)** - Depends on trained model
5. **Component 5 (Testing)** - Validates everything

---

## Notes

- Each task should be completable in 15-30 minutes
- Mark tasks with `[x]` when done
- Update the progress table after each component
- Run tests after each component before moving to next
- Commit after each component completion