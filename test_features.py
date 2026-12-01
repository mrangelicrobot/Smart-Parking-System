"""
Test suite for Component 2: Feature Extraction (src/recognition/features.py)

Tests all public functions and validates acceptance criteria from PHASE2_TASKS.md.
Run from project root: python test_features.py
"""

import numpy as np
from pathlib import Path

from src.recognition.features import (
    extract_color_histogram,
    detect_spoiler,
    detect_roof_openness,
    detect_nose_pointedness,
    compute_shape_metrics,
    extract_features,
    extract_features_batch,
)
from src.recognition.preprocessing import load_image, resize_image, to_hsv

DATASET = Path("data/raw_dataset")
PASS = "[PASS]"
FAIL = "[FAIL]"


def _load(class_name: str, idx: int = 0):
    """Load a resized BGR image from the dataset (new naming:
    {CLS}_{car_type}_{i}.png — take the idx-th image of the class)."""
    matches = sorted((DATASET / class_name).glob(f"{class_name}_*.png"))
    path = matches[idx]
    return resize_image(load_image(path)), path


def _load_type(class_name: str, car_type: str, idx: int = 0):
    """Load the idx-th image of a *specific* car type. `car_type` is the
    full file prefix, e.g. "SPORT_SPORT" or "SEDAN_HYBRID_SEDAN_CABRIO"
    (class prefix included) — used by the trait tests so that hybrid
    designs (mixed traits within a category) don't skew the expected
    trait relationships."""
    matches = sorted((DATASET / class_name).glob(f"{car_type}_*.png"))
    path = matches[idx % len(matches)]
    return resize_image(load_image(path)), path


def report(label: str, ok: bool, detail: str = ""):
    tag = PASS if ok else FAIL
    suffix = f" — {detail}" if detail else ""
    print(f"  {tag} {label}{suffix}")
    return ok


# ---------------------------------------------------------------------------
# 2.2 Color histogram
# ---------------------------------------------------------------------------
def test_color_histogram():
    print("\n" + "=" * 60)
    print("2.2  Color Histogram")
    print("=" * 60)
    ok = True

    img, _ = _load("SEDAN")
    hsv = to_hsv(img)
    hist = extract_color_histogram(hsv)

    ok &= report("shape is (512,)", hist.shape == (512,), str(hist.shape))
    ok &= report("dtype is float32", hist.dtype == np.float32, str(hist.dtype))
    ok &= report("sums to ~1.0", abs(hist.sum() - 1.0) < 1e-5, f"sum={hist.sum():.6f}")
    ok &= report("all values >= 0", (hist >= 0).all())

    # Custom bins
    hist8 = extract_color_histogram(hsv, bins=(4, 4, 4))
    ok &= report("custom bins (4,4,4) -> (64,)", hist8.shape == (64,), str(hist8.shape))

    return ok


# ---------------------------------------------------------------------------
# 2.3  Spoiler detection
# ---------------------------------------------------------------------------
def test_spoiler_detection():
    print("\n" + "=" * 60)
    print("2.3  Spoiler Detection")
    print("=" * 60)
    ok = True

    n = 10  # sample size for statistical test
    sport_scores, sedan_scores, suv_scores = [], [], []

    for i in range(n):
        img, _ = _load_type("SPORT", "SPORT_SPORT", i)
        sport_scores.append(detect_spoiler(img))
        img, _ = _load_type("SEDAN", "SEDAN_SEDAN", i)
        sedan_scores.append(detect_spoiler(img))
        img, _ = _load_type("SUV", "SUV_SUV", i)
        suv_scores.append(detect_spoiler(img))

    ms = np.mean(sport_scores)
    md = np.mean(sedan_scores)
    mu = np.mean(suv_scores)

    ok &= report("return value in [0,1] for SPORT", 0.0 <= ms <= 1.0, f"mean={ms:.3f}")
    ok &= report("return value in [0,1] for SEDAN", 0.0 <= md <= 1.0, f"mean={md:.3f}")
    ok &= report("return value in [0,1] for SUV",   0.0 <= mu <= 1.0, f"mean={mu:.3f}")
    ok &= report("SPORT score > SEDAN score",  ms > md, f"sport={ms:.3f} sedan={md:.3f}")
    ok &= report("SPORT score > SUV score",    ms > mu, f"sport={ms:.3f} suv={mu:.3f}")

    return ok


# ---------------------------------------------------------------------------
# 2.4  Roof openness detection
# ---------------------------------------------------------------------------
def test_roof_openness():
    print("\n" + "=" * 60)
    print("2.4  Roof Openness Detection")
    print("=" * 60)
    ok = True

    n = 10
    sport_scores, sedan_scores, suv_scores = [], [], []

    for i in range(n):
        img, _ = _load_type("SPORT", "SPORT_SPORT", i)
        sport_scores.append(detect_roof_openness(img))
        img, _ = _load_type("SEDAN", "SEDAN_SEDAN", i)
        sedan_scores.append(detect_roof_openness(img))
        img, _ = _load_type("SUV", "SUV_SUV", i)
        suv_scores.append(detect_roof_openness(img))

    ms = np.mean(sport_scores)
    md = np.mean(sedan_scores)
    mu = np.mean(suv_scores)

    ok &= report("return value in [0,1] for SPORT", 0.0 <= ms <= 1.0, f"mean={ms:.3f}")
    ok &= report("return value in [0,1] for SEDAN", 0.0 <= md <= 1.0, f"mean={md:.3f}")
    ok &= report("return value in [0,1] for SUV",   0.0 <= mu <= 1.0, f"mean={mu:.3f}")
    ok &= report("SPORT score > SEDAN score", ms > md, f"sport={ms:.3f} sedan={md:.3f}")
    ok &= report("SPORT score > SUV score",   ms > mu, f"sport={ms:.3f} suv={mu:.3f}")

    return ok


# ---------------------------------------------------------------------------
# 2.5  Nose pointedness detection
# ---------------------------------------------------------------------------
def test_nose_pointedness():
    print("\n" + "=" * 60)
    print("2.5  Nose Pointedness Detection")
    print("=" * 60)
    ok = True

    n = 10
    sport_scores, sedan_scores, suv_scores = [], [], []

    for i in range(n):
        img, _ = _load_type("SPORT", "SPORT_SPORT", i)
        sport_scores.append(detect_nose_pointedness(img))
        img, _ = _load_type("SEDAN", "SEDAN_SEDAN", i)
        sedan_scores.append(detect_nose_pointedness(img))
        img, _ = _load_type("SUV", "SUV_SUV", i)
        suv_scores.append(detect_nose_pointedness(img))

    ms = np.mean(sport_scores)
    md = np.mean(sedan_scores)
    mu = np.mean(suv_scores)

    ok &= report("return value in [0,1] for SPORT", 0.0 <= ms <= 1.0, f"mean={ms:.3f}")
    ok &= report("return value in [0,1] for SEDAN", 0.0 <= md <= 1.0, f"mean={md:.3f}")
    ok &= report("return value in [0,1] for SUV",   0.0 <= mu <= 1.0, f"mean={mu:.3f}")
    ok &= report("SPORT score > SUV score",  ms > mu, f"sport={ms:.3f} suv={mu:.3f}")
    ok &= report("SEDAN score > SUV score",  md > mu, f"sedan={md:.3f} suv={mu:.3f}")

    return ok


# ---------------------------------------------------------------------------
# 2.6  Shape metrics
# ---------------------------------------------------------------------------
def test_shape_metrics():
    print("\n" + "=" * 60)
    print("2.6  Shape Metrics")
    print("=" * 60)
    ok = True

    img, _ = _load("SEDAN")
    m = compute_shape_metrics(img)

    ok &= report("returns dict",          isinstance(m, dict))
    ok &= report("has aspect_ratio key",  "aspect_ratio" in m)
    ok &= report("has compactness key",   "compactness" in m)
    ok &= report("has extent key",        "extent" in m)
    ok &= report("aspect_ratio > 0",      m["aspect_ratio"] > 0, f"{m['aspect_ratio']:.3f}")
    ok &= report("compactness in (0,1]",  0 < m["compactness"] <= 1.0, f"{m['compactness']:.3f}")
    ok &= report("extent in (0,1]",       0 < m["extent"] <= 1.0, f"{m['extent']:.3f}")

    # SUV should be boxier (higher compactness) than SPORT/SEDAN
    def _first_n(cls, n=10):
        return sorted((DATASET / cls).glob(f"{cls}_*.png"))[:n]

    suv_compact  = np.mean([compute_shape_metrics(resize_image(load_image(
        p)))["compactness"] for p in _first_n("SUV")])
    sed_compact  = np.mean([compute_shape_metrics(resize_image(load_image(
        p)))["compactness"] for p in _first_n("SEDAN")])

    ok &= report("SUV more compact than SEDAN",
                 suv_compact > sed_compact,
                 f"suv={suv_compact:.3f} sedan={sed_compact:.3f}")

    return ok


# ---------------------------------------------------------------------------
# 2.7  Combined feature vector
# ---------------------------------------------------------------------------
def test_extract_features():
    print("\n" + "=" * 60)
    print("2.7  Combined Feature Vector (extract_features)")
    print("=" * 60)
    ok = True

    _, path = _load("SEDAN")
    vec = extract_features(path)

    ok &= report("shape is (518,)",   vec.shape == (518,), str(vec.shape))
    ok &= report("dtype is float32",  vec.dtype == np.float32, str(vec.dtype))
    ok &= report("no NaN values",     not np.isnan(vec).any())
    ok &= report("no Inf values",     not np.isinf(vec).any())

    # First 512 dims should still sum to ~1 (normalized histogram part)
    color_part = vec[:512]
    ok &= report("color part sums to ~1.0",
                 abs(color_part.sum() - 1.0) < 1e-4,
                 f"sum={color_part.sum():.6f}")

    # Shape dims should all be in [0,1]
    shape_part = vec[512:]
    ok &= report("shape dims in [0,1]",
                 (shape_part >= 0.0).all() and (shape_part <= 1.0).all(),
                 str(shape_part.round(3)))

    return ok


# ---------------------------------------------------------------------------
# 2.8  Batch feature extraction
# ---------------------------------------------------------------------------
def test_extract_features_batch():
    print("\n" + "=" * 60)
    print("2.8  Batch Feature Extraction")
    print("=" * 60)
    ok = True

    # Small batch: 3 images, one per class
    # (new naming: {CLS}_{car_type}_{i}.png — take the first of each)
    paths = [
        sorted((DATASET / cls).glob(f"{cls}_*.png"))[0]
        for cls in ("SEDAN", "SUV", "SPORT")
    ]
    batch = extract_features_batch(paths)

    ok &= report("shape is (3, 518)",   batch.shape == (3, 518), str(batch.shape))
    ok &= report("dtype is float32",    batch.dtype == np.float32)
    ok &= report("no NaN values",       not np.isnan(batch).any())

    # Full dataset batch
    all_paths = (
        sorted((DATASET / "SEDAN").glob("SEDAN_*.png")) +
        sorted((DATASET / "SUV").glob("SUV_*.png")) +
        sorted((DATASET / "SPORT").glob("SPORT_*.png"))
    )
    full_batch = extract_features_batch(all_paths)
    n_expected = len(all_paths)
    ok &= report(f"full dataset shape ({n_expected}, 518)",
                 full_batch.shape == (n_expected, 518), str(full_batch.shape))

    # Feature vectors should differ across classes on average
    sed_mean  = full_batch[:50].mean(axis=0)
    suv_mean  = full_batch[50:100].mean(axis=0)
    sport_mean = full_batch[100:].mean(axis=0)
    sed_suv_dist  = float(np.linalg.norm(sed_mean - suv_mean))
    sed_spt_dist  = float(np.linalg.norm(sed_mean - sport_mean))
    ok &= report("SEDAN vs SUV feature vectors differ",
                 sed_suv_dist > 0.01, f"L2={sed_suv_dist:.4f}")
    ok &= report("SEDAN vs SPORT feature vectors differ",
                 sed_spt_dist > 0.01, f"L2={sed_spt_dist:.4f}")

    return ok


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    print("\n" + "=" * 60)
    print("FEATURE EXTRACTION MODULE TEST SUITE")
    print("=" * 60)

    if not DATASET.exists():
        print(f"[FAIL] Dataset not found: {DATASET}")
        return

    counts = {c: len(list((DATASET / c).glob(f"{c}_*.png")))
              for c in ("SEDAN", "SUV", "SPORT")}
    for c, n in counts.items():
        print(f"  {c}: {n} images")
    if any(n == 0 for n in counts.values()):
        print("[FAIL] Dataset incomplete — run 'LAST CAR CG.py' first")
        return

    results = []
    try:
        results.append(test_color_histogram())
        results.append(test_spoiler_detection())
        results.append(test_roof_openness())
        results.append(test_nose_pointedness())
        results.append(test_shape_metrics())
        results.append(test_extract_features())
        results.append(test_extract_features_batch())
    except Exception as exc:
        import traceback
        print(f"\n[FAIL] Unexpected error: {exc}")
        traceback.print_exc()
        return

    print("\n" + "=" * 60)
    passed = sum(results)
    total = len(results)
    if passed == total:
        print(f"[PASS] ALL {total} TEST GROUPS PASSED")
    else:
        print(f"[FAIL] {total - passed}/{total} GROUPS FAILED")
    print("=" * 60)


if __name__ == "__main__":
    main()
