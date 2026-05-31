"""Calculate Attention Score for each ROI from a saliency heatmap."""
import argparse
import json
import csv
from pathlib import Path

import cv2
import numpy as np


def load_heatmap(path: str) -> np.ndarray:
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise FileNotFoundError(f"Heatmap not found: {path}")
    return img.astype(np.float32) / 255.0


def compute_scores(heatmap: np.ndarray, rois: list[dict]) -> list[dict]:
    total_sum = heatmap.sum()
    total_mean = heatmap.mean()
    results = []
    for roi in rois:
        x1, y1, x2, y2 = roi["x1"], roi["y1"], roi["x2"], roi["y2"]
        region = heatmap[y1:y2, x1:x2]
        roi_sum = region.sum()
        roi_mean = region.mean() if region.size > 0 else 0.0
        score = (roi_sum / total_sum * 100) if total_sum > 0 else 0.0
        density = (roi_mean / total_mean) if total_mean > 0 else 0.0
        expected = roi.get("expected", "")
        match = _match_label(score, expected)
        match_density = _match_density(density, expected)
        results.append({
            "name": roi["name"],
            "x1": x1, "y1": y1, "x2": x2, "y2": y2,
            "score": round(float(score), 2),
            "density": round(float(density), 2),
            "expected": expected,
            "match": match,
            "match_density": match_density,
        })
    return results


def _match_density(density: float, expected: str) -> str:
    thresholds = {"high": 1.5, "medium": 0.8, "low": 0.0}
    if expected not in thresholds:
        return "N/A"
    return "OK" if density >= thresholds[expected] else "MISMATCH"


def _match_label(score: float, expected: str) -> str:
    thresholds = {"high": 20.0, "medium": 10.0, "low": 0.0}
    if expected not in thresholds:
        return "N/A"
    return "OK" if score >= thresholds[expected] else "MISMATCH"


def save_csv(results: list[dict], output_path: str) -> None:
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["name", "x1", "y1", "x2", "y2", "score", "density", "expected", "match", "match_density"])
        writer.writeheader()
        writer.writerows(results)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--heatmap", required=True)
    parser.add_argument("--rois", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    heatmap = load_heatmap(args.heatmap)
    with open(args.rois, encoding="utf-8") as f:
        rois = json.load(f)

    results = compute_scores(heatmap, rois)
    save_csv(results, args.output)

    for r in results:
        print(f"{r['name']:25s} score={r['score']:6.2f}%  density={r['density']:5.2f}x  [{r['match']}/{r['match_density']}]")


if __name__ == "__main__":
    main()
