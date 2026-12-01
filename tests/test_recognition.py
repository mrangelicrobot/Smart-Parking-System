"""
Full test suite for Phase 2 recognition module.
Covers Components 1-4: preprocessing, features, training, predictor.

Run from project root:
    pytest tests/test_recognition.py -v
"""

import numpy as np
import pytest
from pathlib import Path

# ── paths ──────────────────────────────────────────────────────────────────
DATASET = Path("data/raw_dataset")
MODEL_PATH = Path("models/vehicle_classifier.joblib")
CLASSES = ["SEDAN", "SUV", "SPORT"]


def _img_path(cls: str, idx: int = 0) -> Path:
    # New dataset naming: {cls}_{car_type}_{i}.png — find the idx-th
    # image of this class regardless of car type.
    matches = sorted((DATASET / cls).glob(f"{cls}_*.png"))
    if not matches:
        raise FileNotFoundError(f"No images for {cls} in {DATASET / cls}")
    return matches[idx]


# ═══════════════════════════════════════════════════════════════════════════
# Fixtures
# ═══════════════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def sedan_path():
    return _img_path("SEDAN", 0)

@pytest.fixture(scope="session")
def suv_path():
    return _img_path("SUV", 0)

@pytest.fixture(scope="session")
def sport_path():
    return _img_path("SPORT", 0)

@pytest.fixture(scope="session")
def one_per_class(sedan_path, suv_path, sport_path):
    return [sedan_path, suv_path, sport_path]

@pytest.fixture(scope="session")
def all_paths():
    paths = []
    for cls in CLASSES:
        paths += sorted((DATASET / cls).glob(f"{cls}_*.png"))
    return paths

@pytest.fixture(scope="session")
def bgr_image(sedan_path):
    from src.recognition.preprocessing import load_image, resize_image
    return resize_image(load_image(sedan_path))

@pytest.fixture(scope="session")
def hsv_image(bgr_image):
    from src.recognition.preprocessing import to_hsv
    return to_hsv(bgr_image)

@pytest.fixture(scope="session")
def feature_vector(sedan_path):
    from src.recognition.features import extract_features
    return extract_features(sedan_path)

@pytest.fixture(scope="session")
def trained_bundle():
    from src.recognition.predictor import load_model
    return load_model(MODEL_PATH)


# ═══════════════════════════════════════════════════════════════════════════
# 5.2  Preprocessing
# ═══════════════════════════════════════════════════════════════════════════

class TestPreprocessing:

    def test_load_image_valid(self, sedan_path):
        from src.recognition.preprocessing import load_image
        img = load_image(sedan_path)
        assert img is not None
        assert img.ndim == 3
        assert img.shape[2] == 3

    def test_load_image_missing(self, tmp_path):
        from src.recognition.preprocessing import load_image
        with pytest.raises(FileNotFoundError):
            load_image(tmp_path / "no_such_file.png")

    def test_load_image_not_a_file(self, tmp_path):
        from src.recognition.preprocessing import load_image
        with pytest.raises(ValueError):
            load_image(tmp_path)  # directory, not file

    def test_resize_shape(self, bgr_image):
        from src.recognition.preprocessing import resize_image
        # already 100×100 from fixture; resize again to confirm
        resized = resize_image(bgr_image, (100, 100))
        assert resized.shape == (100, 100, 3)

    def test_resize_custom_size(self, bgr_image):
        from src.recognition.preprocessing import resize_image
        resized = resize_image(bgr_image, (64, 64))
        assert resized.shape == (64, 64, 3)

    def test_normalize_range(self, bgr_image):
        from src.recognition.preprocessing import normalize_image
        norm = normalize_image(bgr_image)
        assert norm.dtype == np.float32
        assert norm.min() >= 0.0
        assert norm.max() <= 1.0

    def test_normalize_shape_preserved(self, bgr_image):
        from src.recognition.preprocessing import normalize_image
        norm = normalize_image(bgr_image)
        assert norm.shape == bgr_image.shape

    def test_to_hsv_shape(self, bgr_image, hsv_image):
        assert hsv_image.shape == bgr_image.shape

    def test_to_hsv_dtype(self, hsv_image):
        assert hsv_image.dtype == np.uint8

    def test_preprocess_batch_shape(self, one_per_class):
        from src.recognition.preprocessing import preprocess_batch
        batch = preprocess_batch(one_per_class, augment=False)
        assert batch.shape == (3, 100, 100, 3)
        assert batch.dtype == np.float32

    def test_preprocess_batch_augmented(self, one_per_class):
        from src.recognition.preprocessing import preprocess_batch
        batch = preprocess_batch(one_per_class, augment=True, n_augment=2)
        assert batch.shape == (9, 100, 100, 3)


# ═══════════════════════════════════════════════════════════════════════════
# 5.3  Feature Extraction
# ═══════════════════════════════════════════════════════════════════════════

class TestFeatureExtraction:

    def test_color_histogram_shape(self, hsv_image):
        from src.recognition.features import extract_color_histogram
        hist = extract_color_histogram(hsv_image)
        assert hist.shape == (512,)

    def test_color_histogram_normalized(self, hsv_image):
        from src.recognition.features import extract_color_histogram
        hist = extract_color_histogram(hsv_image)
        assert abs(hist.sum() - 1.0) < 1e-5

    def test_color_histogram_non_negative(self, hsv_image):
        from src.recognition.features import extract_color_histogram
        hist = extract_color_histogram(hsv_image)
        assert (hist >= 0).all()

    def test_detect_spoiler_range(self):
        from src.recognition.preprocessing import load_image, resize_image
        from src.recognition.features import detect_spoiler
        for cls in CLASSES:
            img = resize_image(load_image(_img_path(cls)))
            score = detect_spoiler(img)
            assert 0.0 <= score <= 1.0, f"{cls} spoiler score out of range: {score}"

    def test_detect_roof_range(self):
        from src.recognition.preprocessing import load_image, resize_image
        from src.recognition.features import detect_roof_openness
        for cls in CLASSES:
            img = resize_image(load_image(_img_path(cls)))
            score = detect_roof_openness(img)
            assert 0.0 <= score <= 1.0, f"{cls} roof score out of range: {score}"

    def test_detect_nose_range(self):
        from src.recognition.preprocessing import load_image, resize_image
        from src.recognition.features import detect_nose_pointedness
        for cls in CLASSES:
            img = resize_image(load_image(_img_path(cls)))
            score = detect_nose_pointedness(img)
            assert 0.0 <= score <= 1.0, f"{cls} nose score out of range: {score}"

    def test_shape_metrics_keys(self, bgr_image):
        from src.recognition.features import compute_shape_metrics
        m = compute_shape_metrics(bgr_image)
        assert "aspect_ratio" in m
        assert "compactness" in m
        assert "extent" in m

    def test_shape_metrics_values(self, bgr_image):
        from src.recognition.features import compute_shape_metrics
        m = compute_shape_metrics(bgr_image)
        assert m["aspect_ratio"] > 0
        assert 0 < m["compactness"] <= 1.0
        assert 0 < m["extent"] <= 1.0

    def test_extract_features_shape(self, feature_vector):
        assert feature_vector.shape == (518,)

    def test_extract_features_dtype(self, feature_vector):
        assert feature_vector.dtype == np.float32

    def test_extract_features_no_nan(self, feature_vector):
        assert not np.isnan(feature_vector).any()

    def test_extract_features_per_class(self):
        from src.recognition.features import extract_features
        for cls in CLASSES:
            vec = extract_features(_img_path(cls))
            assert vec.shape == (518,), f"Wrong shape for {cls}"
            assert not np.isnan(vec).any(), f"NaN in {cls} features"


# ═══════════════════════════════════════════════════════════════════════════
# 5.4  Model Training
# ═══════════════════════════════════════════════════════════════════════════

class TestModelTraining:

    def test_load_dataset_count(self):
        from src.recognition.train_model import load_dataset
        paths, labels = load_dataset()
        assert len(paths) == len(labels)
        assert len(paths) > 0
        assert len(paths) % 3 == 0  # equal count per class

    def test_load_dataset_balanced(self):
        from src.recognition.train_model import load_dataset
        _, labels = load_dataset()
        counts = [int((labels == cls_idx).sum()) for cls_idx in range(3)]
        assert counts[0] == counts[1] == counts[2] and counts[0] > 0

    def test_split_data_sizes(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import load_dataset, split_data
        paths, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, X_test, y_train, y_test = split_data(X, labels)
        assert X_train.shape[0] + X_test.shape[0] == len(paths)
        assert X_test.shape[0] == int(len(paths) * 0.2)

    def test_split_data_stratified(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import load_dataset, split_data
        paths, labels = load_dataset()
        X = extract_features_batch(all_paths)
        _, _, y_train, y_test = split_data(X, labels)
        for cls_idx in range(3):
            expected = int((labels == cls_idx).sum() * 0.2)
            assert int((y_test == cls_idx).sum()) == expected

    def test_train_decision_tree(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import load_dataset, split_data, train_decision_tree
        _, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, _, y_train, _ = split_data(X, labels)
        model = train_decision_tree(X_train, y_train)
        assert hasattr(model, "predict")

    def test_train_knn(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import load_dataset, split_data, train_knn
        _, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, _, y_train, _ = split_data(X, labels)
        model = train_knn(X_train, y_train)
        assert hasattr(model, "predict")

    def test_cross_validate_keys(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import (load_dataset, split_data,
                                                  train_decision_tree,
                                                  cross_validate_model)
        _, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, _, y_train, _ = split_data(X, labels)
        model = train_decision_tree(X_train, y_train)
        cv = cross_validate_model(model, X, labels, cv=3)
        for key in ("accuracy", "precision_macro", "recall_macro", "f1_macro"):
            assert key in cv
            assert "mean" in cv[key]
            assert "std" in cv[key]

    def test_evaluate_on_test_keys(self, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import (load_dataset, split_data,
                                                  train_decision_tree,
                                                  evaluate_on_test)
        _, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, X_test, y_train, y_test = split_data(X, labels)
        model = train_decision_tree(X_train, y_train)
        ev = evaluate_on_test(model, X_test, y_test)
        for key in ("accuracy", "confusion_matrix", "per_class", "macro"):
            assert key in ev
        assert ev["confusion_matrix"] is not None
        assert len(ev["confusion_matrix"]) == 3

    def test_save_load_round_trip(self, tmp_path, all_paths):
        from src.recognition.features import extract_features_batch
        from src.recognition.train_model import (load_dataset, split_data,
                                                  train_decision_tree,
                                                  save_model)
        from src.recognition.predictor import load_model
        _, labels = load_dataset()
        X = extract_features_batch(all_paths)
        X_train, _, y_train, _ = split_data(X, labels)
        model = train_decision_tree(X_train, y_train)
        out_path = tmp_path / "test_model.joblib"
        save_model(model, out_path, {"class_names": CLASSES})
        bundle = load_model(out_path)
        assert bundle["model"] is not None
        assert bundle["class_names"] == CLASSES


# ═══════════════════════════════════════════════════════════════════════════
# 5.5  Predictor
# ═══════════════════════════════════════════════════════════════════════════

class TestPredictor:

    def test_predict_vehicle_structure(self, sedan_path):
        from src.recognition.predictor import predict_vehicle
        result = predict_vehicle(sedan_path)
        assert "vehicle_type" in result
        assert "confidence" in result
        assert "probabilities" in result

    def test_predict_vehicle_type_valid(self):
        from src.recognition.predictor import predict_vehicle
        for cls in CLASSES:
            result = predict_vehicle(_img_path(cls))
            assert result["vehicle_type"] in CLASSES, \
                f"Got unexpected type: {result['vehicle_type']}"

    def test_predict_vehicle_confidence_range(self):
        from src.recognition.predictor import predict_vehicle
        for cls in CLASSES:
            result = predict_vehicle(_img_path(cls))
            assert 0.0 <= result["confidence"] <= 1.0

    def test_predict_vehicle_probabilities_sum(self):
        from src.recognition.predictor import predict_vehicle
        for cls in CLASSES:
            result = predict_vehicle(_img_path(cls))
            prob_sum = sum(result["probabilities"].values())
            assert abs(prob_sum - 1.0) < 1e-4, \
                f"Probabilities sum to {prob_sum}, expected 1.0"

    def test_predict_vehicle_probabilities_keys(self, sedan_path):
        from src.recognition.predictor import predict_vehicle
        result = predict_vehicle(sedan_path)
        for cls in CLASSES:
            assert cls in result["probabilities"]

    def test_predict_vehicle_correct_class(self):
        """Each class should predict its own type on at least 80% of samples."""
        from src.recognition.predictor import predict_batch
        for cls in CLASSES:
            paths = sorted((DATASET / cls).glob(f"{cls}_*.png"))
            results = predict_batch(paths)
            correct = sum(1 for r in results if r.get("vehicle_type") == cls)
            accuracy = correct / len(results)
            assert accuracy >= 0.80, \
                f"{cls}: accuracy {accuracy:.2f} < 0.80"

    def test_predict_vehicle_missing_image(self, tmp_path):
        from src.recognition.predictor import predict_vehicle
        result = predict_vehicle(tmp_path / "no_image.png")
        assert result["vehicle_type"] is None
        assert "error" in result

    def test_predict_vehicle_missing_model(self, sedan_path, tmp_path):
        from src.recognition.predictor import predict_vehicle
        result = predict_vehicle(sedan_path, model_path=tmp_path / "no_model.joblib")
        assert result["vehicle_type"] is None
        assert "error" in result

    def test_predict_batch_length(self, one_per_class):
        from src.recognition.predictor import predict_batch
        results = predict_batch(one_per_class)
        assert len(results) == 3

    def test_predict_batch_consistency(self, one_per_class):
        """Batch results must match individual results."""
        from src.recognition.predictor import predict_vehicle, predict_batch
        batch = predict_batch(one_per_class)
        for path, batch_result in zip(one_per_class, batch):
            single = predict_vehicle(path)
            assert batch_result["vehicle_type"] == single["vehicle_type"]

    def test_predict_batch_with_bad_path(self, sedan_path, tmp_path):
        from src.recognition.predictor import predict_batch
        paths = [sedan_path, tmp_path / "bad.png"]
        results = predict_batch(paths)
        assert len(results) == 2
        assert results[0]["vehicle_type"] in CLASSES
        assert results[1]["vehicle_type"] is None


# ═══════════════════════════════════════════════════════════════════════════
# 5.6  Integration test
# ═══════════════════════════════════════════════════════════════════════════

class TestIntegration:

    def test_full_pipeline_per_class(self):
        """preprocess → features → predict for one image per class."""
        from src.recognition.preprocessing import load_image, resize_image
        from src.recognition.features import extract_features
        from src.recognition.predictor import predict_vehicle
        for cls in CLASSES:
            path = _img_path(cls)
            img = resize_image(load_image(path))
            assert img.shape == (100, 100, 3)
            vec = extract_features(path)
            assert vec.shape == (518,)
            result = predict_vehicle(path)
            assert result["vehicle_type"] in CLASSES

    def test_overall_accuracy_above_threshold(self, all_paths):
        """Full dataset must score > 80% accuracy."""
        from src.recognition.predictor import predict_batch
        # Truth label comes from the directory (class folder) each
        # image lives in, so the count per class no longer matters.
        true_labels = [p.parent.name for p in all_paths]
        results = predict_batch(all_paths)
        correct = sum(1 for pred, true in zip(results, true_labels)
                      if pred.get("vehicle_type") == true)
        accuracy = correct / len(all_paths)
        assert accuracy >= 0.80, f"Overall accuracy {accuracy:.3f} < 0.80"
