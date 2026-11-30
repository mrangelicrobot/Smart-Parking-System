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
- [ ] Create `src/recognition/preprocessing.py` file
- [ ] Add module docstring with purpose and public API
- [ ] Import required libraries (cv2, numpy, pathlib)

### 1.2 Implement image loading and validation
- [ ] Function `load_image(image_path: str) -> np.ndarray`
  - [ ] Load image using OpenCV
  - [ ] Validate file exists and is readable
  - [ ] Handle grayscale vs color images
  - [ ] Return BGR format numpy array
- [ ] **Acceptance:** Loads PNG/JPG, raises clear error for invalid paths

### 1.3 Implement resize and normalization
- [ ] Function `resize_image(image: np.ndarray, target_size: tuple = (100, 100)) -> np.ndarray`
  - [ ] Resize to target size using INTER_AREA interpolation
  - [ ] Preserve aspect ratio with padding if needed
- [ ] Function `normalize_image(image: np.ndarray) -> np.ndarray`
  - [ ] Convert pixel values from [0, 255] to [0.0, 1.0] float32
  - [ ] Handle both uint8 and float inputs
- [ ] **Acceptance:** All images normalized to 100x100x3 float32 [0,1]

### 1.4 Implement color space conversion
- [ ] Function `to_hsv(image: np.ndarray) -> np.ndarray`
  - [ ] Convert BGR to HSV color space
  - [ ] Return HSV float32 in [0,1] range
- [ ] **Acceptance:** Correct HSV conversion verified against known values

### 1.5 Implement optional augmentation (for training robustness)
- [ ] Function `augment_image(image: np.ndarray) -> np.ndarray`
  - [ ] Random brightness variation (±20%)
  - [ ] Random rotation (±5 degrees)
  - [ ] Random horizontal flip (50% chance)
- [ ] Function `create_augmented_batch(images: list, n_augment: int = 2) -> list`
  - [ ] Generate augmented versions for training set
- [ ] **Acceptance:** Augmented images maintain label integrity

### 1.6 Implement batch preprocessing pipeline
- [ ] Function `preprocess_batch(image_paths: list, augment: bool = False) -> np.ndarray`
  - [ ] Load, resize, normalize, convert to HSV
  - [ ] Stack into batch array (N, H, W, C)
- [ ] **Acceptance:** Processes list of paths → (N, 100, 100, 3) array

---

## Component 2: Feature Extraction - `src/recognition/features.py`

### 2.1 Create features module structure
- [ ] Create `src/recognition/features.py` file
- [ ] Add module docstring with purpose and public API
- [ ] Import required libraries (cv2, numpy, skimage.feature)

### 2.2 Implement color histogram extraction
- [ ] Function `extract_color_histogram(hsv_image: np.ndarray, bins: tuple = (8, 8, 8)) -> np.ndarray`
  - [ ] Compute 3D HSV histogram with specified bins
  - [ ] Normalize histogram to unit L1 norm
  - [ ] Flatten to 1D feature vector (512 dims for 8×8×8)
- [ ] **Acceptance:** Returns (512,) vector, sums to 1.0

### 2.3 Implement spoiler detection (shape feature)
- [ ] Function `detect_spoiler(image: np.ndarray) -> float`
  - [ ] Analyze rear 20% of image for horizontal edge
  - [ ] Use Canny edge detection + Hough line transform
  - [ ] Return confidence score [0, 1]
- [ ] **Acceptance:** High score for SPORT (has spoiler), low for SEDAN/SUV

### 2.4 Implement roof openness detection
- [ ] Function `detect_roof_openness(image: np.ndarray) -> float`
  - [ ] Analyze roof region (top 30% of car body)
  - [ ] Compare interior pixel intensity (dark = open/convertible)
  - [ ] Return openness score [0, 1]
- [ ] **Acceptance:** High score for SPORT (convertible), low for SEDAN/SUV (closed)

### 2.5 Implement nose pointedness detection
- [ ] Function `detect_nose_pointedness(image: np.ndarray) -> float`
  - [ ] Find front contour of vehicle
  - [ ] Compute curvature/sharpness at nose tip
  - [ ] Return pointedness score [0, 1]
- [ ] **Acceptance:** High for SEDAN/SPORT (pointed), low for SUV (flat)

### 2.6 Implement aspect ratio and compactness metrics
- [ ] Function `compute_shape_metrics(image: np.ndarray) -> dict`
  - [ ] Aspect ratio (width / height of bounding box)
  - [ ] Compactness (4π × area / perimeter²)
  - [ ] Extent (area / bounding box area)
  - [ ] Return dict with 3 float values
- [ ] **Acceptance:** Distinguishes boxy SUV from streamlined SPORT/SEDAN

### 2.7 Implement combined feature extraction
- [ ] Function `extract_features(image_path: str) -> np.ndarray`
  - [ ] Load and preprocess image
  - [ ] Extract color histogram (512 dims)
  - [ ] Extract shape features (spoiler, roof, nose, aspect, compactness, extent = 6 dims)
  - [ ] Concatenate into single feature vector (518 dims)
- [ ] **Acceptance:** Returns (518,) feature vector for any valid image

### 2.8 Implement batch feature extraction
- [ ] Function `extract_features_batch(image_paths: list) -> np.ndarray`
  - [ ] Process multiple images
  - [ ] Return (N, 518) feature matrix
- [ ] **Acceptance:** Processes full dataset efficiently

---

## Component 3: Model Training - `src/recognition/train_model.py`

### 3.1 Create training module structure
- [ ] Create `src/recognition/train_model.py` file
- [ ] Add module docstring with purpose
- [ ] Import sklearn, joblib, numpy, pathlib

### 3.2 Implement dataset loading
- [ ] Function `load_dataset(data_dir: str) -> tuple`
  - [ ] Scan `data/raw_dataset/{SEDAN,SUV,SPORT}/` directories
  - [ ] Return (image_paths, labels) where labels are 0,1,2
  - [ ] Verify 50 images per class (150 total)
- [ ] **Acceptance:** Loads all 150 images with correct labels

### 3.3 Implement train/test split
- [ ] Function `split_data(X, y, test_size: float = 0.2, random_state: int = 42)`
  - [ ] Stratified split to maintain class balance
  - [ ] Return X_train, X_test, y_train, y_test
- [ ] **Acceptance:** 120 train / 30 test, 40/10 per class

### 3.4 Implement classifier training (Decision Tree)
- [ ] Function `train_decision_tree(X_train, y_train) -> DecisionTreeClassifier`
  - [ ] Configure: max_depth=10, min_samples_split=5, random_state=42
  - [ ] Fit on training data
- [ ] **Acceptance:** Trained model with reasonable depth

### 3.5 Implement classifier training (K-Nearest Neighbors)
- [ ] Function `train_knn(X_train, y_train) -> KNeighborsClassifier`
  - [ ] Configure: n_neighbors=5, weights='distance', metric='euclidean'
  - [ ] Fit on training data
- [ ] **Acceptance:** Trained KNN model

### 3.6 Implement cross-validation evaluation
- [ ] Function `cross_validate_model(model, X, y, cv: int = 5) -> dict`
  - [ ] StratifiedKFold with 5 folds
  - [ ] Compute: accuracy, precision, recall, f1 per class
  - [ ] Return dict with mean ± std for each metric
- [ ] **Acceptance:** CV results for both models

### 3.7 Implement test set evaluation
- [ ] Function `evaluate_on_test(model, X_test, y_test) -> dict`
  - [ ] Predict on test set
  - [ ] Compute confusion matrix
  - [ ] Per-class precision, recall, f1
  - [ ] Overall accuracy
- [ ] **Acceptance:** Complete metrics report

### 3.8 Implement model comparison and selection
- [ ] Function `compare_models(models: dict, X_test, y_test) -> str`
  - [ ] Compare DT vs KNN on test metrics
  - [ ] Select best by macro F1-score
  - [ ] Return best model name
- [ ] **Acceptance:** Clear winner selected with justification

### 3.9 Implement model persistence
- [ ] Function `save_model(model, path: str = "models/vehicle_classifier.joblib")`
  - [ ] Create models/ directory if not exists
  - [ ] Save with joblib.dump()
  - [ ] Save metadata: model type, feature names, class mapping, CV scores
- [ ] **Acceptance:** Model loads correctly, metadata preserved

### 3.10 Implement main training pipeline
- [ ] Function `main()`
  - [ ] Load dataset
  - [ ] Extract features for all images
  - [ ] Train both models
  - [ ] Cross-validate both
  - [ ] Evaluate on test set
  - [ ] Select and save best model
  - [ ] Print summary report
- [ ] **Acceptance:** Running `python -m src.recognition.train_model` trains and saves model

---

## Component 4: Inference Interface - `src/recognition/predictor.py`

### 4.1 Create predictor module structure
- [ ] Create `src/recognition/predictor.py` file
- [ ] Add module docstring with public API
- [ ] Import joblib, numpy, pathlib

### 4.2 Implement model loading
- [ ] Function `load_model(model_path: str = "models/vehicle_classifier.joblib") -> dict`
  - [ ] Load model and metadata
  - [ ] Return dict with model, class_names, feature_info
- [ ] **Acceptance:** Loads saved model with all metadata

### 4.3 Implement prediction function (core requirement)
- [ ] Function `predict_vehicle(image_path: str) -> dict`
  - [ ] Load and preprocess image
  - [ ] Extract features
  - [ ] Predict class and probabilities
  - [ ] Return: `{"vehicle_type": "SEDAN|SUV|SPORT", "confidence": float, "probabilities": {"SEDAN": float, "SUV": float, "SPORT": float}}`
- [ ] **Acceptance:** Matches exact contract from PROJECT_MASTER_GUIDE.md

### 4.4 Implement batch prediction
- [ ] Function `predict_batch(image_paths: list) -> list`
  - [ ] Process multiple images
  - [ ] Return list of prediction dicts
- [ ] **Acceptance:** Efficient batch processing

### 4.5 Implement error handling
- [ ] Handle missing/invalid image paths gracefully
- [ ] Handle corrupted images
- [ ] Handle missing model file
- [ ] Return structured error responses
- [ ] **Acceptance:** No uncaught exceptions, clear error messages

---

## Component 5: Testing - `tests/test_recognition.py`

### 5.1 Create test file structure
- [ ] Create `tests/test_recognition.py` file
- [ ] Import pytest, numpy, and recognition modules
- [ ] Add fixtures for test data paths

### 5.2 Test preprocessing module
- [ ] Test `load_image` with valid/invalid paths
- [ ] Test `resize_image` produces correct shape
- [ ] Test `normalize_image` produces [0,1] range
- [ ] Test `to_hsv` conversion correctness
- [ ] Test `preprocess_batch` output shape

### 5.3 Test feature extraction module
- [ ] Test `extract_color_histogram` returns 512-d vector summing to 1
- [ ] Test `detect_spoiler` returns [0,1] score
- [ ] Test `detect_roof_openness` returns [0,1] score
- [ ] Test `detect_nose_pointedness` returns [0,1] score
- [ ] Test `compute_shape_metrics` returns 3 metrics
- [ ] Test `extract_features` returns 518-d vector
- [ ] Test feature extraction on sample from each class

### 5.4 Test model training module
- [ ] Test `load_dataset` returns 150 paths, balanced labels
- [ ] Test `split_data` maintains stratification
- [ ] Test both classifiers train without error
- [ ] Test `cross_validate_model` returns expected metrics
- [ ] Test `evaluate_on_test` produces confusion matrix
- [ ] Test `save_model` / `load_model` round-trip

### 5.5 Test predictor module (critical)
- [ ] Test `predict_vehicle` returns correct dict structure
- [ ] Test `vehicle_type` is one of: SEDAN, SUV, SPORT
- [ ] Test `confidence` in [0, 1]
- [ ] Test `probabilities` sums to 1.0, has all 3 keys
- [ ] Test predictions on sample images from each class
- [ ] Test error handling for invalid inputs
- [ ] Test batch prediction consistency

### 5.6 Integration test
- [ ] Full pipeline: preprocess → features → predict
- [ ] Verify model achieves >80% accuracy on test set
- [ ] **Acceptance:** All tests pass, model meets minimum accuracy

---

## Progress Tracking

| Component | Total Tasks | Completed | In Progress | Blocked |
|-----------|-------------|-----------|-------------|---------|
| 1. Preprocessing | 12 | 0 | 0 | 0 |
| 2. Feature Extraction | 15 | 0 | 0 | 0 |
| 3. Model Training | 18 | 0 | 0 | 0 |
| 4. Predictor | 9 | 0 | 0 | 0 |
| 5. Testing | 25 | 0 | 0 | 0 |
| **Total** | **79** | **0** | **0** | **0** |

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