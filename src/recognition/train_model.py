"""
Model training module for vehicle classification.

Public API:
- load_dataset(data_dir) -> (image_paths, labels)
- split_data(X, y, test_size, random_state) -> 4-tuple
- train_decision_tree(X_train, y_train) -> DecisionTreeClassifier
- train_knn(X_train, y_train) -> KNeighborsClassifier
- cross_validate_model(model, X, y, cv) -> dict
- evaluate_on_test(model, X_test, y_test) -> dict
- compare_models(models, X_test, y_test) -> str
- save_model(model, path, metadata) -> None
- main() -> runs the full training pipeline

Run:  python -m src.recognition.train_model
"""

import numpy as np
import joblib
from pathlib import Path
from typing import Dict, List, Tuple, Union

from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_validate
from sklearn.metrics import (accuracy_score, precision_score, recall_score,
                             f1_score, confusion_matrix)

from src.recognition.features import extract_features, extract_features_batch

CLASS_NAMES = ["SEDAN", "SUV", "SPORT"]
DEFAULT_DATA_DIR = "data/raw_dataset"
DEFAULT_MODEL_PATH = "models/vehicle_classifier.joblib"


def load_dataset(data_dir: Union[str, Path] = DEFAULT_DATA_DIR) -> Tuple[List[Path], np.ndarray]:
    """
    Scan the dataset directories and return paths and integer labels.

    Args:
        data_dir: Root dataset directory containing SEDAN/, SUV/, SPORT/

    Returns:
        tuple: (image_paths, labels) — labels are 0=SEDAN, 1=SUV, 2=SPORT

    Raises:
        FileNotFoundError: If the data directory or class folders are missing
    """
    root = Path(data_dir)
    if not root.exists():
        raise FileNotFoundError(f"Dataset directory not found: {root}")

    image_paths: List[Path] = []
    labels: List[int] = []

    for label_idx, class_name in enumerate(CLASS_NAMES):
        class_dir = root / class_name
        if not class_dir.exists():
            raise FileNotFoundError(f"Class directory not found: {class_dir}")
        paths = sorted(class_dir.glob(f"{class_name}_*.png"))
        if len(paths) == 0:
            raise FileNotFoundError(
                f"No images found for class {class_name} in {class_dir}")
        image_paths.extend(paths)
        labels.extend([label_idx] * len(paths))

    return image_paths, np.array(labels, dtype=np.int64)


def split_data(X: np.ndarray, y: np.ndarray,
               test_size: float = 0.2,
               random_state: int = 42) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Stratified train/test split preserving class balance.

    Args:
        X: Feature matrix (N, 518)
        y: Integer labels (N,)
        test_size: Fraction for testing. Default 0.2
        random_state: Random seed for reproducibility

    Returns:
        tuple: (X_train, X_test, y_train, y_test)
    """
    return train_test_split(
        X, y, test_size=test_size, random_state=random_state, stratify=y
    )


def train_decision_tree(X_train: np.ndarray, y_train: np.ndarray) -> DecisionTreeClassifier:
    """
    Train a Decision Tree classifier.

    Args:
        X_train: Training features (N, 518)
        y_train: Training labels (N,)

    Returns:
        DecisionTreeClassifier: Fitted model
    """
    model = DecisionTreeClassifier(
        max_depth=10,
        min_samples_split=5,
        random_state=42
    )
    model.fit(X_train, y_train)
    return model


def train_knn(X_train: np.ndarray, y_train: np.ndarray) -> KNeighborsClassifier:
    """
    Train a K-Nearest Neighbors classifier.

    Args:
        X_train: Training features (N, 518)
        y_train: Training labels (N,)

    Returns:
        KNeighborsClassifier: Fitted model
    """
    model = KNeighborsClassifier(
        n_neighbors=5,
        weights="distance",
        metric="euclidean"
    )
    model.fit(X_train, y_train)
    return model


def cross_validate_model(model, X: np.ndarray, y: np.ndarray, cv: int = 5) -> Dict:
    """
    Stratified k-fold cross-validation with accuracy, precision, recall, F1.

    Args:
        model: A sklearn estimator (unfitted is fine)
        X: Full feature matrix
        y: Full label vector
        cv: Number of folds. Default 5

    Returns:
        dict: {metric: {"mean": float, "std": float}} for
              accuracy, precision_macro, recall_macro, f1_macro
    """
    scoring = {
        "accuracy": "accuracy",
        "precision_macro": "precision_macro",
        "recall_macro": "recall_macro",
        "f1_macro": "f1_macro",
    }
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    results = cross_validate(model, X, y, cv=skf, scoring=scoring)

    summary = {}
    for metric in scoring:
        scores = results[f"test_{metric}"]
        summary[metric] = {
            "mean": float(scores.mean()),
            "std": float(scores.std()),
            "folds": [float(s) for s in scores],
        }
    return summary


def evaluate_on_test(model, X_test: np.ndarray, y_test: np.ndarray) -> Dict:
    """
    Evaluate a fitted model on the held-out test set.

    Args:
        model: Fitted sklearn classifier
        X_test: Test features
        y_test: Test labels

    Returns:
        dict with keys:
        - accuracy: float
        - confusion_matrix: 3x3 list
        - per_class: {class_name: {precision, recall, f1}}
        - macro: {precision, recall, f1}
    """
    y_pred = model.predict(X_test)

    cm = confusion_matrix(y_test, y_pred, labels=[0, 1, 2])

    per_class = {}
    for idx, name in enumerate(CLASS_NAMES):
        # One-vs-rest for this class
        y_true_bin = (y_test == idx).astype(int)
        y_pred_bin = (y_pred == idx).astype(int)
        tp = int(((y_pred_bin == 1) & (y_true_bin == 1)).sum())
        fp = int(((y_pred_bin == 1) & (y_true_bin == 0)).sum())
        fn = int(((y_pred_bin == 0) & (y_true_bin == 1)).sum())
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)
              if (precision + recall) > 0 else 0.0)
        per_class[name] = {"precision": precision, "recall": recall, "f1": f1}

    return {
        "accuracy": float(accuracy_score(y_test, y_pred)),
        "confusion_matrix": cm.tolist(),
        "per_class": per_class,
        "macro": {
            "precision": float(precision_score(y_test, y_pred, average="macro", zero_division=0)),
            "recall": float(recall_score(y_test, y_pred, average="macro", zero_division=0)),
            "f1": float(f1_score(y_test, y_pred, average="macro", zero_division=0)),
        },
        "y_pred": y_pred.tolist(),
    }


def compare_models(models: Dict[str, object],
                   X_test: np.ndarray, y_test: np.ndarray) -> Tuple[str, Dict]:
    """
    Compare fitted models on the test set and select the best by macro F1.

    Args:
        models: {name: fitted_model}
        X_test, y_test: Held-out data

    Returns:
        tuple: (best_model_name, {name: evaluation_dict})
    """
    evaluations = {}
    for name, model in models.items():
        evaluations[name] = evaluate_on_test(model, X_test, y_test)

    best_name = max(evaluations,
                    key=lambda n: evaluations[n]["macro"]["f1"])
    return best_name, evaluations


def save_model(model, path: Union[str, Path] = DEFAULT_MODEL_PATH,
               metadata: Dict = None) -> None:
    """
    Save a fitted model and its metadata with joblib.

    Args:
        model: Fitted sklearn classifier
        path: Output file path. Default models/vehicle_classifier.joblib
        metadata: Dict with model type, features, classes, CV scores
    """
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": model,
        "metadata": metadata or {},
    }
    joblib.dump(payload, out_path)


def main() -> None:
    """Run the full training pipeline and save the best model."""
    print("=" * 60)
    print("VEHICLE CLASSIFIER TRAINING PIPELINE")
    print("=" * 60)

    # 1. Load dataset
    print("\n[1/7] Loading dataset...")
    image_paths, labels = load_dataset(DEFAULT_DATA_DIR)
    print(f"      {len(image_paths)} images "
          f"({[int((labels == i).sum()) for i in range(3)]} per class)")

    # 2. Extract features
    print("[2/7] Extracting features (518 dims per image)...")
    X = extract_features_batch(image_paths)
    print(f"      Feature matrix: {X.shape}")

    # 3. Split
    print("[3/7] Splitting data (80/20 stratified)...")
    X_train, X_test, y_train, y_test = split_data(X, labels)
    print(f"      Train: {X_train.shape[0]}, Test: {X_test.shape[0]}")

    # 4. Train both models
    print("[4/7] Training Decision Tree and KNN...")
    models = {
        "DecisionTree": train_decision_tree(X_train, y_train),
        "KNN": train_knn(X_train, y_train),
    }

    # 5. Cross-validate
    print("[5/7] Cross-validating (5-fold stratified)...")
    cv_results = {}
    for name, model in models.items():
        cv_results[name] = cross_validate_model(model, X, labels, cv=5)
        r = cv_results[name]
        print(f"      {name}: acc={r['accuracy']['mean']:.3f}+/-{r['accuracy']['std']:.3f}  "
              f"macroF1={r['f1_macro']['mean']:.3f}+/-{r['f1_macro']['std']:.3f}")

    # 6. Evaluate on test set and select best
    print("[6/7] Evaluating on test set...")
    best_name, evals = compare_models(models, X_test, y_test)
    for name, ev in evals.items():
        print(f"      {name}: accuracy={ev['accuracy']:.3f}, "
              f"macroF1={ev['macro']['f1']:.3f}")
    print(f"      Best model: {best_name}")

    ev = evals[best_name]
    print("\n      Confusion matrix (rows=true, cols=predicted):")
    print(f"      classes: {CLASS_NAMES}")
    for i, row in enumerate(ev["confusion_matrix"]):
        print(f"      {CLASS_NAMES[i]:>7}: {row}")

    # 7. Save best model
    print("\n[7/7] Saving model...")
    best_model = models[best_name]
    metadata = {
        "model_type": best_name,
        "class_names": CLASS_NAMES,
        "feature_dims": int(X.shape[1]),
        "feature_names": (
            [f"hist_{i}" for i in range(512)] +
            ["spoiler", "roof_openness", "nose_pointedness",
             "aspect_ratio", "compactness", "extent"]
        ),
        "train_size": int(X_train.shape[0]),
        "test_size": int(X_test.shape[0]),
        "test_accuracy": ev["accuracy"],
        "test_macro_f1": ev["macro"]["f1"],
        "cv_results": cv_results[best_name],
    }
    save_model(best_model, DEFAULT_MODEL_PATH, metadata)
    print(f"      Saved to {DEFAULT_MODEL_PATH}")

    print("\n" + "=" * 60)
    print("TRAINING COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
