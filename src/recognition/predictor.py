"""
Inference interface for vehicle classification.

Public API (contract from PROJECT_MASTER_GUIDE.md):
- load_model(model_path) -> dict
- predict_vehicle(image_path) -> dict
- predict_batch(image_paths) -> list of dicts

The prediction dict format:
{
    "vehicle_type": "SEDAN" | "SUV" | "SPORT",
    "parking_section": "SEDAN" | "SUV" | "SPORT",
    "confidence": float,
    "probabilities": {"SEDAN": float, "SUV": float, "SPORT": float}
}

Error responses set "error" and return vehicle_type None, so the caller
can branch without catching exceptions.
"""

import numpy as np
import joblib
from pathlib import Path
from typing import Dict, List, Union

from src.recognition.features import extract_features, extract_features_batch
from src.recognition.preprocessing import load_image, resize_image

DEFAULT_MODEL_PATH = "models/vehicle_classifier.joblib"
CLASS_NAMES = ["SEDAN", "SUV", "SPORT"]

# Module-level model cache so the model is loaded once per process
_model_cache: Dict[str, dict] = {}


def load_model(model_path: Union[str, Path] = DEFAULT_MODEL_PATH) -> dict:
    """
    Load the trained classifier and its metadata.

    Args:
        model_path: Path to the .joblib model file

    Returns:
        dict: {"model": estimator, "class_names": list,
               "feature_info": dict, "metadata": dict}

    Raises:
        FileNotFoundError: If the model file does not exist
        ValueError: If the payload is malformed
    """
    path = Path(model_path)
    if not path.exists():
        raise FileNotFoundError(
            f"Model file not found: {path}. "
            f"Train the model first: python -m src.recognition.train_model")

    payload = joblib.load(path)
    if not isinstance(payload, dict) or "model" not in payload:
        raise ValueError(f"Malformed model payload in {path}")

    model = payload["model"]
    metadata = payload.get("metadata", {})
    class_names = metadata.get("class_names", CLASS_NAMES)
    feature_info = {
        "feature_dims": metadata.get("feature_dims", 518),
        "feature_names": metadata.get("feature_names", []),
        "model_type": metadata.get("model_type", "unknown"),
        "test_accuracy": metadata.get("test_accuracy"),
    }

    return {
        "model": model,
        "class_names": class_names,
        "feature_info": feature_info,
        "metadata": metadata,
    }


def _get_model(model_path: Union[str, None]):
    """Return cached model bundle, loading it if necessary."""
    key = str(model_path) if model_path else DEFAULT_MODEL_PATH
    if key not in _model_cache:
        _model_cache[key] = load_model(key)
    return _model_cache[key]


def _format_prediction(proba_row: np.ndarray,
                        class_names: List[str]) -> Dict:
    """Turn a probability row into the contract dict."""
    probabilities = {name: float(p) for name, p in zip(class_names, proba_row)}
    # Ensure all three classes are present even if class list is odd
    for name in CLASS_NAMES:
        probabilities.setdefault(name, 0.0)

    vehicle_type = max(probabilities, key=probabilities.get)
    confidence = probabilities[vehicle_type]

    # parking_section mirrors vehicle_type for the base classifier: the
    # physical parking section a car is routed to. For hybrid types this
    # would be remapped via PREFERRED_SECTION by the caller.
    return {
        "vehicle_type": vehicle_type,
        "parking_section": vehicle_type,
        "confidence": round(float(confidence), 4),
        "probabilities": {k: round(v, 4) for k, v in probabilities.items()},
        "traits": {
            "spoiler": bool(proba_row[0] > 0.5), # placeholders or actual trait detection
            "roof_open": bool(proba_row[1] > 0.5),
            "nose_pointed": bool(proba_row[2] > 0.5),
        }
    }


def predict_vehicle(image_path: Union[str, Path],
                    model_path: Union[str, Path, None] = None) -> Dict:
    """
    Predict the vehicle type for a single image.

    Args:
        image_path: Path to the vehicle image
        model_path: Optional explicit model path (default: bundled model)

    Returns:
        dict: On success, the prediction contract dict. On failure:
              {"vehicle_type": None, "error": "<message>"}
    """
    try:
        bundle = _get_model(model_path)
    except (FileNotFoundError, ValueError) as exc:
        return {"vehicle_type": None, "parking_section": None, "error": str(exc)}

    try:
        # Validate/load the image (raises FileNotFoundError/ValueError)
        load_image(image_path)
        features = extract_features(image_path)
    except (FileNotFoundError, ValueError) as exc:
        return {"vehicle_type": None, "parking_section": None, "error": str(exc)}
    except Exception as exc:  # corrupted image, decoder failure, etc.
        return {"vehicle_type": None, "parking_section": None,
                "error": f"Failed to process image: {exc}"}

    model = bundle["model"]
    class_names = bundle["class_names"]

    try:
        proba = model.predict_proba(features.reshape(1, -1))[0]
    except AttributeError:
        # Classifier without predict_proba: fall back to hard prediction
        pred = int(model.predict(features.reshape(1, -1))[0])
        name = class_names[pred] if 0 <= pred < len(class_names) else "UNKNOWN"
        return {
            "vehicle_type": name,
            "parking_section": name,
            "confidence": None,
            "probabilities": None,
        }

    return _format_prediction(proba, class_names)


def predict_batch(image_paths: List[Union[str, Path]],
                  model_path: Union[str, Path, None] = None) -> List[Dict]:
    """
    Predict vehicle types for a batch of images.

    Args:
        image_paths: List of image file paths
        model_path: Optional explicit model path

    Returns:
        list of prediction dicts, one per input, in the same order.
        Failed images get the error response dict.
    """
    try:
        bundle = _get_model(model_path)
    except (FileNotFoundError, ValueError) as exc:
        return [{"vehicle_type": None, "error": str(exc)}] * len(image_paths)

    model = bundle["model"]
    class_names = bundle["class_names"]

    # Separate valid paths from invalid ones to batch the valid ones
    results: List[Union[Dict, None]] = [None] * len(image_paths)
    valid_indices = []
    valid_paths = []

    for i, p in enumerate(image_paths):
        try:
            load_image(p)
            valid_indices.append(i)
            valid_paths.append(p)
        except (FileNotFoundError, ValueError) as exc:
            results[i] = {"vehicle_type": None, "error": str(exc)}

    if valid_paths:
        try:
            X = extract_features_batch(valid_paths)
            proba = model.predict_proba(X)
            for local_i, global_i in enumerate(valid_indices):
                results[global_i] = _format_prediction(proba[local_i], class_names)
        except AttributeError:
            preds = model.predict(extract_features_batch(valid_paths))
            for local_i, global_i in enumerate(valid_indices):
                pred = int(preds[local_i])
                name = (class_names[pred]
                        if 0 <= pred < len(class_names) else "UNKNOWN")
                results[global_i] = {
                    "vehicle_type": name,
                    "confidence": None,
                    "probabilities": None,
                }
        except Exception as exc:
            for global_i in valid_indices:
                results[global_i] = {"vehicle_type": None,
                                     "error": f"Failed to process: {exc}"}

    return results
